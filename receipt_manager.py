"""
Receipt Management System for Expense Tracker
Features: Image upload, OCR text extraction, receipt categorization, expense matching
"""

import os
import sqlite3
import base64
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import pandas as pd
from PIL import Image, ImageEnhance, ImageFilter
import cv2
import numpy as np
from dataclasses import dataclass
import json
import shutil

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    print("Warning: pytesseract not available. OCR functionality will be limited.")

@dataclass
class ReceiptData:
    id: int
    expense_id: int
    file_path: str
    file_name: str
    file_size: int
    mime_type: str
    extracted_text: str
    merchant_name: str
    total_amount: float
    date: str
    confidence_score: float
    created_at: datetime

class ReceiptProcessor:
    """Process and extract data from receipt images"""
    
    def __init__(self):
        self.supported_formats = ['.jpg', '.jpeg', '.png', '.tiff', '.bmp', '.webp']
        self.min_confidence = 0.5
    
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """Preprocess image for better OCR results"""
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not read image: {image_path}")
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Apply denoising
            denoised = cv2.fastNlMeansDenoising(gray)
            
            # Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(denoised, (5, 5), 0)
            
            # Apply adaptive thresholding
            thresh = cv2.adaptiveThreshold(
                blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
            )
            
            # Morphological operations to clean up
            kernel = np.ones((1, 1), np.uint8)
            cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            
            return cleaned
            
        except Exception as e:
            print(f"Error preprocessing image: {e}")
            return None
    
    def extract_text_from_image(self, image_path: str) -> Dict[str, any]:
        """Extract text from receipt image using OCR"""
        if not TESSERACT_AVAILABLE:
            return {
                'text': '',
                'confidence': 0.0,
                'error': 'OCR not available - install pytesseract'
            }
        
        try:
            # Preprocess image
            processed_image = self.preprocess_image(image_path)
            
            if processed_image is None:
                return {
                    'text': '',
                    'confidence': 0.0,
                    'error': 'Could not process image'
                }
            
            # Configure tesseract
            custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,-:$ '
            
            # Extract text with confidence scores
            data = pytesseract.image_to_data(processed_image, config=custom_config, output_type=pytesseract.Output.DICT)
            
            # Filter out low-confidence text
            text_parts = []
            confidences = []
            
            for i in range(len(data['text'])):
                if int(data['conf'][i]) > 30:  # Confidence threshold
                    text = data['text'][i].strip()
                    if text:
                        text_parts.append(text)
                        confidences.append(int(data['conf'][i]))
            
            full_text = ' '.join(text_parts)
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            return {
                'text': full_text,
                'confidence': avg_confidence / 100.0,  # Convert to 0-1 scale
                'error': None
            }
            
        except Exception as e:
            return {
                'text': '',
                'confidence': 0.0,
                'error': str(e)
            }
    
    def extract_receipt_data(self, text: str) -> Dict[str, any]:
        """Extract structured data from receipt text"""
        import re
        
        data = {
            'merchant_name': '',
            'total_amount': 0.0,
            'date': '',
            'items': [],
            'confidence': 0.0
        }
        
        if not text:
            return data
        
        # Extract merchant name (usually at the top)
        lines = text.split('\n')
        if lines:
            # Look for common merchant patterns
            merchant_patterns = [
                r'^([A-Z][A-Z\s&]+[A-Z])\s*$',  # All caps merchant names
                r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*$',  # Title case merchant names
            ]
            
            for line in lines[:5]:  # Check first 5 lines
                line = line.strip()
                for pattern in merchant_patterns:
                    match = re.match(pattern, line)
                    if match and len(line) > 3:
                        data['merchant_name'] = line
                        break
                if data['merchant_name']:
                    break
        
        # Extract total amount
        total_patterns = [
            r'total[:\s]*\$?(\d+\.\d{2})',
            r'subtotal[:\s]*\$?(\d+\.\d{2})',
            r'amount[:\s]*\$?(\d+\.\d{2})',
            r'(\d+\.\d{2})\s*(?:total|subtotal)',
            r'\$(\d+\.\d{2})\s*$',  # Amount at end of line
        ]
        
        for pattern in total_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                try:
                    amounts = [float(match) for match in matches]
                    data['total_amount'] = max(amounts)  # Take the largest amount found
                    break
                except ValueError:
                    continue
        
        # Extract date
        date_patterns = [
            r'(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})',
            r'(\d{4}[\/\-]\d{1,2}[\/\-]\d{1,2})',
            r'(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w*\s+\d{2,4})',
        ]
        
        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                data['date'] = matches[0]
                break
        
        # Extract individual items (basic implementation)
        item_patterns = [
            r'([A-Za-z\s]+)\s+\$?(\d+\.\d{2})',
            r'([A-Za-z\s]+)\s+(\d+\.\d{2})',
        ]
        
        for pattern in item_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                item_name = match[0].strip()
                try:
                    item_price = float(match[1])
                    if item_price > 0:
                        data['items'].append({
                            'name': item_name,
                            'price': item_price
                        })
                except ValueError:
                    continue
        
        # Calculate confidence based on extracted data
        confidence = 0.0
        if data['merchant_name']:
            confidence += 0.3
        if data['total_amount'] > 0:
            confidence += 0.4
        if data['date']:
            confidence += 0.2
        if data['items']:
            confidence += 0.1
        
        data['confidence'] = min(confidence, 1.0)
        
        return data


class ReceiptManager:
    """Manage receipt storage and processing"""
    
    def __init__(self, db, storage_path: str = "receipts"):
        self.db = db
        self.storage_path = storage_path
        self.processor = ReceiptProcessor()
        
        # Create storage directory
        os.makedirs(storage_path, exist_ok=True)
        
        # Initialize database
        self.init_database()
    
    def init_database(self):
        """Initialize receipt database tables"""
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS receipts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    expense_id INTEGER,
                    file_path TEXT NOT NULL,
                    file_name TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    mime_type TEXT NOT NULL,
                    extracted_text TEXT,
                    merchant_name TEXT,
                    total_amount REAL,
                    receipt_date TEXT,
                    confidence_score REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (expense_id) REFERENCES expenses (id)
                )
            ''')
            
            conn.commit()
    
    def upload_receipt(self, file_path: str, expense_id: int = None) -> Dict[str, any]:
        """Upload and process a receipt image"""
        try:
            # Validate file
            if not os.path.exists(file_path):
                return {'success': False, 'error': 'File does not exist'}
            
            file_name = os.path.basename(file_path)
            file_extension = os.path.splitext(file_name)[1].lower()
            
            if file_extension not in self.processor.supported_formats:
                return {
                    'success': False, 
                    'error': f'Unsupported file format. Supported: {", ".join(self.processor.supported_formats)}'
                }
            
            # Get file info
            file_size = os.path.getsize(file_path)
            mime_type = self._get_mime_type(file_extension)
            
            # Generate unique filename
            file_hash = self._generate_file_hash(file_path)
            unique_filename = f"{file_hash}{file_extension}"
            storage_path = os.path.join(self.storage_path, unique_filename)
            
            # Copy file to storage
            shutil.copy2(file_path, storage_path)
            
            # Process receipt
            ocr_result = self.processor.extract_text_from_image(storage_path)
            
            if ocr_result['error']:
                return {'success': False, 'error': f"OCR processing failed: {ocr_result['error']}"}
            
            # Extract structured data
            receipt_data = self.processor.extract_receipt_data(ocr_result['text'])
            
            # Save to database
            receipt_id = self._save_receipt_to_db(
                expense_id=expense_id,
                file_path=storage_path,
                file_name=file_name,
                file_size=file_size,
                mime_type=mime_type,
                extracted_text=ocr_result['text'],
                merchant_name=receipt_data['merchant_name'],
                total_amount=receipt_data['total_amount'],
                receipt_date=receipt_data['date'],
                confidence_score=receipt_data['confidence']
            )
            
            return {
                'success': True,
                'receipt_id': receipt_id,
                'extracted_data': receipt_data,
                'confidence': receipt_data['confidence'],
                'message': 'Receipt processed successfully'
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _get_mime_type(self, extension: str) -> str:
        """Get MIME type for file extension"""
        mime_types = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.tiff': 'image/tiff',
            '.bmp': 'image/bmp',
            '.webp': 'image/webp'
        }
        return mime_types.get(extension, 'application/octet-stream')
    
    def _generate_file_hash(self, file_path: str) -> str:
        """Generate hash for file to ensure uniqueness"""
        with open(file_path, 'rb') as f:
            file_content = f.read()
            return hashlib.md5(file_content).hexdigest()
    
    def _save_receipt_to_db(self, expense_id: int, file_path: str, file_name: str,
                           file_size: int, mime_type: str, extracted_text: str,
                           merchant_name: str, total_amount: float, receipt_date: str,
                           confidence_score: float) -> int:
        """Save receipt data to database"""
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO receipts (expense_id, file_path, file_name, file_size, 
                                   mime_type, extracted_text, merchant_name, total_amount, 
                                   receipt_date, confidence_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (expense_id, file_path, file_name, file_size, mime_type, 
                  extracted_text, merchant_name, total_amount, receipt_date, confidence_score))
            
            conn.commit()
            return cursor.lastrowid
    
    def get_receipts(self, expense_id: int = None) -> List[ReceiptData]:
        """Get receipts, optionally filtered by expense ID"""
        receipts = []
        
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            
            if expense_id:
                cursor.execute('''
                    SELECT * FROM receipts WHERE expense_id = ? ORDER BY created_at DESC
                ''', (expense_id,))
            else:
                cursor.execute('''
                    SELECT * FROM receipts ORDER BY created_at DESC
                ''')
            
            for row in cursor.fetchall():
                receipts.append(ReceiptData(
                    id=row[0],
                    expense_id=row[1],
                    file_path=row[2],
                    file_name=row[3],
                    file_size=row[4],
                    mime_type=row[5],
                    extracted_text=row[6],
                    merchant_name=row[7],
                    total_amount=row[8],
                    date=row[9],
                    confidence_score=row[10],
                    created_at=datetime.fromisoformat(row[11])
                ))
        
        return receipts
    
    def match_receipt_to_expense(self, receipt_id: int, expense_id: int) -> bool:
        """Match a receipt to an existing expense"""
        try:
            with sqlite3.connect(self.db.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    UPDATE receipts SET expense_id = ? WHERE id = ?
                ''', (expense_id, receipt_id))
                
                conn.commit()
                return cursor.rowcount > 0
                
        except Exception as e:
            print(f"Error matching receipt to expense: {e}")
            return False
    
    def get_receipt_image_base64(self, receipt_id: int) -> Optional[str]:
        """Get receipt image as base64 string for display"""
        receipts = self.get_receipts()
        receipt = next((r for r in receipts if r.id == receipt_id), None)
        
        if not receipt or not os.path.exists(receipt.file_path):
            return None
        
        try:
            with open(receipt.file_path, 'rb') as f:
                image_data = f.read()
                return base64.b64encode(image_data).decode('utf-8')
        except Exception as e:
            print(f"Error reading receipt image: {e}")
            return None
    
    def delete_receipt(self, receipt_id: int) -> bool:
        """Delete a receipt and its associated file"""
        try:
            # Get receipt info
            receipts = self.get_receipts()
            receipt = next((r for r in receipts if r.id == receipt_id), None)
            
            if not receipt:
                return False
            
            # Delete file
            if os.path.exists(receipt.file_path):
                os.remove(receipt.file_path)
            
            # Delete from database
            with sqlite3.connect(self.db.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM receipts WHERE id = ?', (receipt_id,))
                conn.commit()
                
                return cursor.rowcount > 0
                
        except Exception as e:
            print(f"Error deleting receipt: {e}")
            return False
    
    def get_receipt_stats(self) -> Dict[str, any]:
        """Get receipt statistics"""
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) FROM receipts')
            total_receipts = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM receipts WHERE expense_id IS NOT NULL')
            matched_receipts = cursor.fetchone()[0]
            
            cursor.execute('SELECT AVG(confidence_score) FROM receipts')
            avg_confidence = cursor.fetchone()[0] or 0
            
            cursor.execute('SELECT SUM(file_size) FROM receipts')
            total_size = cursor.fetchone()[0] or 0
            
            return {
                'total_receipts': total_receipts,
                'matched_receipts': matched_receipts,
                'unmatched_receipts': total_receipts - matched_receipts,
                'average_confidence': avg_confidence,
                'total_size_bytes': total_size,
                'total_size_mb': total_size / (1024 * 1024)
            }


def create_receipt_upload_widget(parent, receipt_manager: ReceiptManager):
    """Create a receipt upload widget for GUI applications"""
    import tkinter as tk
    from tkinter import ttk, filedialog
    
    class ReceiptUploadWidget:
        def __init__(self, parent, receipt_manager):
            self.receipt_manager = receipt_manager
            self.parent = parent
            self.current_receipt_id = None
            
            self.create_widgets()
        
        def create_widgets(self):
            """Create upload widget"""
            # Main frame
            self.frame = ttk.LabelFrame(self.parent, text="📄 Receipt Upload", padding="10")
            self.frame.pack(fill=tk.X, pady=5)
            
            # Upload button
            self.upload_button = ttk.Button(
                self.frame, 
                text="📁 Select Receipt Image", 
                command=self.select_file
            )
            self.upload_button.pack(pady=5)
            
            # Status label
            self.status_label = ttk.Label(self.frame, text="")
            self.status_label.pack(pady=2)
            
            # Progress bar
            self.progress = ttk.Progressbar(self.frame, mode='indeterminate')
            
            # Results frame
            self.results_frame = ttk.Frame(self.frame)
            
            # Extracted data display
            self.data_text = tk.Text(self.results_frame, height=6, wrap=tk.WORD, font=('Segoe UI', 9))
            self.data_scrollbar = ttk.Scrollbar(self.results_frame, orient=tk.VERTICAL, command=self.data_text.yview)
            self.data_text.configure(yscrollcommand=self.data_scrollbar.set)
        
        def select_file(self):
            """Select receipt file for upload"""
            file_path = filedialog.askopenfilename(
                title="Select Receipt Image",
                filetypes=[
                    ("Image files", "*.jpg *.jpeg *.png *.tiff *.bmp *.webp"),
                    ("JPEG files", "*.jpg *.jpeg"),
                    ("PNG files", "*.png"),
                    ("All files", "*.*")
                ]
            )
            
            if file_path:
                self.upload_receipt(file_path)
        
        def upload_receipt(self, file_path: str):
            """Upload and process receipt"""
            # Show progress
            self.progress.pack(pady=5)
            self.progress.start()
            self.status_label.config(text="Processing receipt...")
            
            # Process in background (simplified for demo)
            try:
                result = self.receipt_manager.upload_receipt(file_path)
                
                self.progress.stop()
                self.progress.pack_forget()
                
                if result['success']:
                    self.current_receipt_id = result['receipt_id']
                    self.status_label.config(text="Receipt processed successfully!", foreground="green")
                    self.show_extracted_data(result['extracted_data'])
                else:
                    self.status_label.config(text=f"Error: {result['error']}", foreground="red")
                    
            except Exception as e:
                self.progress.stop()
                self.progress.pack_forget()
                self.status_label.config(text=f"Error: {str(e)}", foreground="red")
        
        def show_extracted_data(self, data: Dict[str, any]):
            """Show extracted receipt data"""
            # Show results frame
            self.results_frame.pack(fill=tk.X, pady=10)
            
            # Clear and populate data text
            self.data_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            self.data_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Format extracted data
            data_text = f"Merchant: {data.get('merchant_name', 'Not detected')}\n"
            data_text += f"Total Amount: ${data.get('total_amount', 0):.2f}\n"
            data_text += f"Date: {data.get('date', 'Not detected')}\n"
            data_text += f"Confidence: {data.get('confidence', 0)*100:.1f}%\n\n"
            
            if data.get('items'):
                data_text += "Items detected:\n"
                for item in data['items']:
                    data_text += f"• {item['name']}: ${item['price']:.2f}\n"
            
            self.data_text.delete(1.0, tk.END)
            self.data_text.insert(tk.END, data_text)
            
            # Add action buttons
            actions_frame = ttk.Frame(self.results_frame)
            actions_frame.pack(fill=tk.X, pady=5)
            
            ttk.Button(actions_frame, text="Match to Expense", 
                      command=self.match_to_expense).pack(side=tk.LEFT, padx=5)
            ttk.Button(actions_frame, text="View Image", 
                      command=self.view_receipt_image).pack(side=tk.LEFT, padx=5)
        
        def match_to_expense(self):
            """Match receipt to expense"""
            # This would open a dialog to select an expense
            # For demo purposes, just show a message
            messagebox.showinfo("Match Receipt", "This would open a dialog to match the receipt to an expense.")
        
        def view_receipt_image(self):
            """View receipt image"""
            if self.current_receipt_id:
                # This would open an image viewer
                # For demo purposes, just show a message
                messagebox.showinfo("View Receipt", "This would open the receipt image for viewing.")
    
    return ReceiptUploadWidget(parent, receipt_manager)


def create_streamlit_receipt_dashboard():
    """Create Streamlit receipt management dashboard"""
    import streamlit as st
    
    @st.cache_resource
    def get_receipt_manager():
        from database_optimized import OptimizedExpenseDatabase
        db = OptimizedExpenseDatabase()
        return ReceiptManager(db)
    
    receipt_manager = get_receipt_manager()
    
    st.header("📄 Receipt Management")
    
    # Upload section
    st.subheader("📁 Upload Receipt")
    
    uploaded_file = st.file_uploader(
        "Choose a receipt image",
        type=['jpg', 'jpeg', 'png', 'tiff', 'bmp', 'webp'],
        help="Upload a clear image of your receipt for automatic processing"
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
        temp_path = f"temp_{uploaded_file.name}"
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # Process receipt
        with st.spinner("Processing receipt..."):
            result = receipt_manager.upload_receipt(temp_path)
        
        # Clean up temp file
        os.remove(temp_path)
        
        if result['success']:
            st.success("Receipt processed successfully!")
            
            # Show extracted data
            data = result['extracted_data']
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Merchant", data.get('merchant_name', 'Not detected'))
                st.metric("Total Amount", f"${data.get('total_amount', 0):.2f}")
                st.metric("Date", data.get('date', 'Not detected'))
                st.metric("Confidence", f"{data.get('confidence', 0)*100:.1f}%")
            
            with col2:
                if data.get('items'):
                    st.write("**Items detected:**")
                    for item in data['items']:
                        st.write(f"• {item['name']}: ${item['price']:.2f}")
            
            # Match to expense
            st.subheader("🔗 Match to Expense")
            
            # Get recent expenses for matching
            expenses_df = receipt_manager.db.get_expenses(limit=20)
            
            if not expenses_df.empty:
                expense_options = {
                    f"{row['date']} - {row['category_name']} - ${row['amount']:.2f}": row['id']
                    for _, row in expenses_df.iterrows()
                }
                
                selected_expense = st.selectbox(
                    "Select expense to match with this receipt",
                    options=list(expense_options.keys()),
                    index=None
                )
                
                if selected_expense and st.button("Match Receipt"):
                    expense_id = expense_options[selected_expense]
                    if receipt_manager.match_receipt_to_expense(result['receipt_id'], expense_id):
                        st.success("Receipt matched to expense successfully!")
                        st.rerun()
                    else:
                        st.error("Failed to match receipt to expense")
            else:
                st.info("No expenses found to match with")
        else:
            st.error(f"Failed to process receipt: {result['error']}")
    
    # Receipt management
    st.subheader("📋 Receipt Management")
    
    # Get receipts
    receipts = receipt_manager.get_receipts()
    
    if receipts:
        # Filter options
        col1, col2 = st.columns(2)
        
        with col1:
            show_matched = st.checkbox("Show matched receipts", value=True)
        
        with col2:
            show_unmatched = st.checkbox("Show unmatched receipts", value=True)
        
        # Filter receipts
        filtered_receipts = []
        for receipt in receipts:
            if show_matched and receipt.expense_id:
                filtered_receipts.append(receipt)
            elif show_unmatched and not receipt.expense_id:
                filtered_receipts.append(receipt)
        
        if filtered_receipts:
            st.write(f"Found {len(filtered_receipts)} receipts")
            
            for receipt in filtered_receipts:
                with st.expander(f"📄 {receipt.file_name} - {receipt.merchant_name or 'Unknown Merchant'}"):
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.write(f"**Merchant:** {receipt.merchant_name or 'Not detected'}")
                        st.write(f"**Amount:** ${receipt.total_amount or 0:.2f}")
                        st.write(f"**Date:** {receipt.date or 'Not detected'}")
                        st.write(f"**Confidence:** {receipt.confidence_score*100:.1f}%")
                        st.write(f"**Uploaded:** {receipt.created_at.strftime('%Y-%m-%d %H:%M')}")
                        
                        if receipt.expense_id:
                            st.success(f"✅ Matched to expense ID: {receipt.expense_id}")
                        else:
                            st.warning("⚠️ Not matched to any expense")
                    
                    with col2:
                        if receipt.expense_id:
                            st.write("**Status:** Matched")
                        else:
                            # Quick match option
                            expenses_df = receipt_manager.db.get_expenses(limit=10)
                            if not expenses_df.empty:
                                expense_options = {
                                    f"{row['date']} - ${row['amount']:.2f}": row['id']
                                    for _, row in expenses_df.iterrows()
                                }
                                
                                selected_expense = st.selectbox(
                                    "Quick match:",
                                    options=list(expense_options.keys()),
                                    key=f"match_{receipt.id}"
                                )
                                
                                if selected_expense and st.button("Match", key=f"btn_{receipt.id}"):
                                    expense_id = expense_options[selected_expense]
                                    if receipt_manager.match_receipt_to_expense(receipt.id, expense_id):
                                        st.success("Matched!")
                                        st.rerun()
                    
                    # Show extracted text
                    if receipt.extracted_text:
                        with st.expander("Extracted Text"):
                            st.text(receipt.extracted_text)
        else:
            st.info("No receipts found matching your criteria")
    else:
        st.info("No receipts uploaded yet")
    
    # Statistics
    st.subheader("📊 Receipt Statistics")
    
    stats = receipt_manager.get_receipt_stats()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Receipts", stats['total_receipts'])
    
    with col2:
        st.metric("Matched", stats['matched_receipts'])
    
    with col3:
        st.metric("Unmatched", stats['unmatched_receipts'])
    
    with col4:
        st.metric("Avg Confidence", f"{stats['average_confidence']*100:.1f}%")
    
    # Storage info
    st.info(f"📦 Storage used: {stats['total_size_mb']:.2f} MB")


# Example usage
def integrate_receipt_management():
    """Example of integrating receipt management with expense tracker"""
    from database_optimized import OptimizedExpenseDatabase
    
    # Initialize components
    db = OptimizedExpenseDatabase()
    receipt_manager = ReceiptManager(db)
    
    # Example: Upload a receipt
    receipt_path = "sample_receipt.jpg"  # Path to a receipt image
    
    if os.path.exists(receipt_path):
        result = receipt_manager.upload_receipt(receipt_path)
        
        if result['success']:
            print(f"Receipt processed successfully!")
            print(f"Extracted data: {result['extracted_data']}")
            
            # Example: Match to an expense
            expenses = db.get_expenses(limit=1)
            if not expenses.empty:
                expense_id = expenses.iloc[0]['id']
                if receipt_manager.match_receipt_to_expense(result['receipt_id'], expense_id):
                    print(f"Receipt matched to expense {expense_id}")
        else:
            print(f"Error processing receipt: {result['error']}")
    
    # Example: Get receipt statistics
    stats = receipt_manager.get_receipt_stats()
    print(f"Receipt statistics: {stats}")


if __name__ == "__main__":
    integrate_receipt_management()
