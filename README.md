# 💰 Personal Expense Tracker

A comprehensive Python application for tracking daily expenses with advanced categorization, reporting, and analytics features. The app provides both a desktop GUI interface (Tkinter) and a modern web interface (Streamlit).

## ✨ Features

### 📊 Core Functionality
- **Add Expenses**: Record daily expenses with date, category, description, and amount
- **Categorization**: Pre-defined categories (Food, Transportation, Shopping, etc.) with custom colors
- **Data Storage**: SQLite database for reliable data persistence
- **Edit/Delete**: Modify or remove existing expense entries

### 📈 Analytics & Reports
- **Dashboard**: Overview with key metrics and quick stats
- **Category Analysis**: Pie charts and bar graphs showing spending by category
- **Time Analysis**: Monthly and weekly spending trends
- **Spending Patterns**: Distribution analysis and insights
- **Export**: CSV export functionality for data portability

### 🎨 User Interfaces
- **Tkinter GUI**: Native desktop application with intuitive interface
- **Streamlit Web**: Modern web interface accessible from any browser
- **Responsive Design**: Clean, professional UI with interactive charts

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Installation

1. **Clone or download the project files**
   ```bash
   # Ensure you have these files:
   # - requirements.txt
   # - database.py
   # - expense_tracker_gui.py
   # - expense_tracker_web.py
   # - run_app.py
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python run_app.py
   ```

### Alternative Launch Methods

#### Desktop GUI (Tkinter)
```bash
python expense_tracker_gui.py
```

#### Web Interface (Streamlit)
```bash
streamlit run expense_tracker_web.py
```

## 📱 Usage Guide

### Desktop GUI (Tkinter)

1. **Adding Expenses**
   - Select date (defaults to today)
   - Choose category from dropdown
   - Enter amount and optional description
   - Click "Add Expense"

2. **Managing Expenses**
   - Right-click on any expense to edit or delete
   - Double-click to edit an expense
   - Use the context menu for options

3. **Reports & Analytics**
   - Click "View Reports" for detailed analytics
   - Three tabs: Category Summary, Monthly Trends, Detailed View
   - Export data using "Export CSV" button

### Web Interface (Streamlit)

1. **Navigation**
   - Use the sidebar to switch between pages
   - Dashboard: Overview and key metrics
   - Add Expense: Form to record new expenses
   - Expense List: View and filter all expenses
   - Reports: Advanced analytics and insights

2. **Dashboard Features**
   - Key metrics cards (total, monthly, transactions, average)
   - Interactive charts for category breakdown and trends
   - Recent expenses table

3. **Advanced Filtering**
   - Date range selection
   - Category filtering
   - Amount range slider
   - Real-time data updates

4. **Reports & Analytics**
   - **Category Analysis**: Bar charts and transaction counts
   - **Time Analysis**: Weekly trends and daily spending patterns
   - **Spending Patterns**: Distribution analysis and top categories
   - **Insights**: AI-powered recommendations and spending insights

## 🗂️ Data Structure

### Database Schema

**Expenses Table**
- `id`: Primary key (auto-increment)
- `date`: Date of expense (YYYY-MM-DD)
- `category`: Expense category
- `description`: Optional description
- `amount`: Expense amount (decimal)
- `created_at`: Timestamp of record creation

**Categories Table**
- `id`: Primary key (auto-increment)
- `name`: Category name (unique)
- `color`: Display color (hex code)

### Default Categories
- 🍕 Food & Dining
- 🚗 Transportation
- 🛍️ Shopping
- 🎬 Entertainment
- 🏥 Healthcare
- ⚡ Utilities
- ✈️ Travel
- 📚 Education
- 📦 Other

## 🔧 Technical Details

### Dependencies
- **streamlit**: Web interface framework
- **pandas**: Data manipulation and analysis
- **matplotlib**: Chart generation for Tkinter
- **seaborn**: Statistical data visualization
- **plotly**: Interactive web charts
- **sqlite3**: Database (built into Python)

### File Structure
```
expense-tracker/
├── database.py              # Database management and operations
├── expense_tracker_gui.py   # Tkinter desktop application
├── expense_tracker_web.py   # Streamlit web application
├── run_app.py              # Application launcher
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── expenses.db            # SQLite database (created automatically)
```

### Database Location
- The SQLite database (`expenses.db`) is created automatically in the project directory
- Data persists between application sessions
- Database can be backed up by copying the `.db` file

## 🎯 Features in Detail

### Smart Categorization
- Pre-defined categories with color coding
- Easy category selection via dropdown menus
- Visual distinction in charts and reports

### Advanced Analytics
- **Trend Analysis**: Monthly and weekly spending patterns
- **Category Breakdown**: Visual representation of spending distribution
- **Spending Velocity**: Cumulative spending over time
- **Daily Patterns**: Average spending by day of week
- **Insights Engine**: AI-powered spending recommendations

### Data Export
- CSV export with customizable date ranges
- Full data portability for external analysis
- Timestamped export files

### User Experience
- **Responsive Design**: Works on desktop and mobile (web interface)
- **Real-time Updates**: Changes reflect immediately
- **Intuitive Navigation**: Easy-to-use interface
- **Data Validation**: Input validation and error handling
- **Context Menus**: Right-click functionality in desktop app

## 🔒 Data Privacy & Security

- **Local Storage**: All data stored locally on your device
- **No Cloud Sync**: Complete privacy and control over your data
- **SQLite Security**: Database file can be password-protected if needed
- **Export Control**: You control when and how data is exported

## 🛠️ Troubleshooting

### Common Issues

1. **Import Errors**
   ```bash
   pip install -r requirements.txt
   ```

2. **Database Permissions**
   - Ensure write permissions in the project directory
   - Check if `expenses.db` file is not locked by another process

3. **Port Conflicts (Streamlit)**
   ```bash
   streamlit run expense_tracker_web.py --server.port 8502
   ```

4. **Display Issues (Tkinter)**
   - Ensure you have a graphical environment
   - On Linux, you may need: `sudo apt-get install python3-tk`

### Getting Help
- Check the console output for error messages
- Ensure all dependencies are installed correctly
- Verify Python version compatibility (3.7+)

## 🚀 Future Enhancements

Potential features for future versions:
- Budget tracking and alerts
- Receipt photo attachment
- Multi-currency support
- Cloud synchronization options
- Mobile app companion
- Advanced reporting templates
- Expense sharing and collaboration

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests
- Improve documentation

---

**Happy Expense Tracking! 💰📊**
