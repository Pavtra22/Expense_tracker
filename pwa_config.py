"""
Progressive Web App (PWA) Configuration for Expense Tracker
Features: Service worker, app manifest, offline functionality, mobile deployment
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import streamlit as st

class PWAConfigurator:
    """Configure Progressive Web App features for the expense tracker"""
    
    def __init__(self, app_name: str = "Expense Tracker", app_short_name: str = "ExpenseTracker"):
        self.app_name = app_name
        self.app_short_name = app_short_name
        self.app_version = "2.0.0"
        self.theme_color = "#2563eb"
        self.background_color = "#ffffff"
        self.display_mode = "standalone"
        
    def create_app_manifest(self) -> Dict:
        """Create PWA app manifest"""
        manifest = {
            "name": self.app_name,
            "short_name": self.app_short_name,
            "version": self.app_version,
            "description": "Personal Expense Tracker with advanced analytics and AI insights",
            "start_url": "/",
            "display": self.display_mode,
            "orientation": "portrait-primary",
            "theme_color": self.theme_color,
            "background_color": self.background_color,
            "lang": "en-US",
            "scope": "/",
            "categories": ["finance", "productivity", "utilities"],
            "icons": [
                {
                    "src": "/icons/icon-72x72.png",
                    "sizes": "72x72",
                    "type": "image/png",
                    "purpose": "any"
                },
                {
                    "src": "/icons/icon-96x96.png",
                    "sizes": "96x96",
                    "type": "image/png",
                    "purpose": "any"
                },
                {
                    "src": "/icons/icon-128x128.png",
                    "sizes": "128x128",
                    "type": "image/png",
                    "purpose": "any"
                },
                {
                    "src": "/icons/icon-144x144.png",
                    "sizes": "144x144",
                    "type": "image/png",
                    "purpose": "any"
                },
                {
                    "src": "/icons/icon-152x152.png",
                    "sizes": "152x152",
                    "type": "image/png",
                    "purpose": "any"
                },
                {
                    "src": "/icons/icon-192x192.png",
                    "sizes": "192x192",
                    "type": "image/png",
                    "purpose": "any"
                },
                {
                    "src": "/icons/icon-384x384.png",
                    "sizes": "384x384",
                    "type": "image/png",
                    "purpose": "any"
                },
                {
                    "src": "/icons/icon-512x512.png",
                    "sizes": "512x512",
                    "type": "image/png",
                    "purpose": "any"
                },
                {
                    "src": "/icons/icon-192x192.png",
                    "sizes": "192x192",
                    "type": "image/png",
                    "purpose": "maskable"
                },
                {
                    "src": "/icons/icon-512x512.png",
                    "sizes": "512x512",
                    "type": "image/png",
                    "purpose": "maskable"
                }
            ],
            "shortcuts": [
                {
                    "name": "Add Expense",
                    "short_name": "Add",
                    "description": "Quickly add a new expense",
                    "url": "/?page=add_expense",
                    "icons": [
                        {
                            "src": "/icons/add-expense-96x96.png",
                            "sizes": "96x96"
                        }
                    ]
                },
                {
                    "name": "View Dashboard",
                    "short_name": "Dashboard",
                    "description": "View expense dashboard",
                    "url": "/?page=dashboard",
                    "icons": [
                        {
                            "src": "/icons/dashboard-96x96.png",
                            "sizes": "96x96"
                        }
                    ]
                },
                {
                    "name": "View Reports",
                    "short_name": "Reports",
                    "description": "View expense reports",
                    "url": "/?page=reports",
                    "icons": [
                        {
                            "src": "/icons/reports-96x96.png",
                            "sizes": "96x96"
                        }
                    ]
                }
            ],
            "screenshots": [
                {
                    "src": "/screenshots/desktop-dashboard.png",
                    "sizes": "1280x720",
                    "type": "image/png",
                    "form_factor": "wide",
                    "label": "Desktop Dashboard View"
                },
                {
                    "src": "/screenshots/mobile-dashboard.png",
                    "sizes": "375x812",
                    "type": "image/png",
                    "form_factor": "narrow",
                    "label": "Mobile Dashboard View"
                }
            ]
        }
        
        return manifest
    
    def create_service_worker(self) -> str:
        """Create service worker for offline functionality"""
        service_worker_js = """
// Service Worker for Expense Tracker PWA
const CACHE_NAME = 'expense-tracker-v2.0.0';
const STATIC_CACHE = 'expense-tracker-static-v2.0.0';
const DYNAMIC_CACHE = 'expense-tracker-dynamic-v2.0.0';

// Files to cache for offline functionality
const STATIC_FILES = [
    '/',
    '/static/css/main.css',
    '/static/js/main.js',
    '/icons/icon-192x192.png',
    '/icons/icon-512x512.png',
    '/manifest.json'
];

// Install event - cache static files
self.addEventListener('install', event => {
    console.log('Service Worker installing...');
    event.waitUntil(
        caches.open(STATIC_CACHE)
            .then(cache => {
                console.log('Caching static files');
                return cache.addAll(STATIC_FILES);
            })
            .catch(err => {
                console.error('Failed to cache static files:', err);
            })
    );
    self.skipWaiting();
});

// Activate event - clean up old caches
self.addEventListener('activate', event => {
    console.log('Service Worker activating...');
    event.waitUntil(
        caches.keys()
            .then(cacheNames => {
                return Promise.all(
                    cacheNames
                        .filter(cacheName => {
                            return cacheName !== STATIC_CACHE && 
                                   cacheName !== DYNAMIC_CACHE;
                        })
                        .map(cacheName => {
                            console.log('Deleting old cache:', cacheName);
                            return caches.delete(cacheName);
                        })
                );
            })
    );
    self.clients.claim();
});

// Fetch event - serve from cache, fallback to network
self.addEventListener('fetch', event => {
    const { request } = event;
    const url = new URL(request.url);
    
    // Skip non-GET requests
    if (request.method !== 'GET') {
        return;
    }
    
    // Skip external requests
    if (url.origin !== location.origin) {
        return;
    }
    
    event.respondWith(
        caches.match(request)
            .then(cachedResponse => {
                // Return cached version if available
                if (cachedResponse) {
                    return cachedResponse;
                }
                
                // Otherwise, fetch from network
                return fetch(request)
                    .then(response => {
                        // Don't cache non-successful responses
                        if (!response || response.status !== 200 || response.type !== 'basic') {
                            return response;
                        }
                        
                        // Clone response for caching
                        const responseToCache = response.clone();
                        
                        // Cache dynamic content
                        caches.open(DYNAMIC_CACHE)
                            .then(cache => {
                                cache.put(request, responseToCache);
                            });
                        
                        return response;
                    })
                    .catch(err => {
                        console.error('Fetch failed:', err);
                        
                        // Return offline page for navigation requests
                        if (request.mode === 'navigate') {
                            return caches.match('/offline.html');
                        }
                        
                        throw err;
                    });
            })
    );
});

// Background sync for offline data
self.addEventListener('sync', event => {
    if (event.tag === 'background-sync') {
        console.log('Background sync triggered');
        event.waitUntil(
            // Sync offline expenses when connection is restored
            syncOfflineExpenses()
        );
    }
});

// Push notification handling
self.addEventListener('push', event => {
    console.log('Push notification received');
    
    const options = {
        body: event.data ? event.data.text() : 'New notification from Expense Tracker',
        icon: '/icons/icon-192x192.png',
        badge: '/icons/badge-72x72.png',
        vibrate: [200, 100, 200],
        data: {
            dateOfArrival: Date.now(),
            primaryKey: 1
        },
        actions: [
            {
                action: 'explore',
                title: 'View Dashboard',
                icon: '/icons/dashboard-96x96.png'
            },
            {
                action: 'close',
                title: 'Close',
                icon: '/icons/close-96x96.png'
            }
        ]
    };
    
    event.waitUntil(
        self.registration.showNotification('Expense Tracker', options)
    );
});

// Notification click handling
self.addEventListener('notificationclick', event => {
    console.log('Notification clicked');
    
    event.notification.close();
    
    if (event.action === 'explore') {
        event.waitUntil(
            clients.openWindow('/?page=dashboard')
        );
    } else if (event.action === 'close') {
        // Just close the notification
    } else {
        // Default action - open app
        event.waitUntil(
            clients.openWindow('/')
        );
    }
});

// Helper function to sync offline expenses
async function syncOfflineExpenses() {
    try {
        // Get offline expenses from IndexedDB
        const offlineExpenses = await getOfflineExpenses();
        
        if (offlineExpenses.length > 0) {
            console.log(`Syncing ${offlineExpenses.length} offline expenses`);
            
            // Send expenses to server
            for (const expense of offlineExpenses) {
                try {
                    const response = await fetch('/api/expenses', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify(expense)
                    });
                    
                    if (response.ok) {
                        // Remove from offline storage
                        await removeOfflineExpense(expense.id);
                        console.log('Expense synced:', expense.id);
                    }
                } catch (err) {
                    console.error('Failed to sync expense:', err);
                }
            }
        }
    } catch (err) {
        console.error('Background sync failed:', err);
    }
}

// Helper function to get offline expenses (placeholder)
async function getOfflineExpenses() {
    // This would interact with IndexedDB to get offline expenses
    // Implementation depends on your offline storage strategy
    return [];
}

// Helper function to remove synced expense (placeholder)
async function removeOfflineExpense(expenseId) {
    // This would remove the expense from IndexedDB
    // Implementation depends on your offline storage strategy
    console.log('Removing offline expense:', expenseId);
}
"""
        
        return service_worker_js
    
    def create_offline_page(self) -> str:
        """Create offline page HTML"""
        offline_html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Offline - {self.app_name}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
        }}
        
        .offline-container {{
            text-align: center;
            padding: 2rem;
            max-width: 500px;
        }}
        
        .offline-icon {{
            font-size: 4rem;
            margin-bottom: 1rem;
        }}
        
        h1 {{
            font-size: 2rem;
            margin-bottom: 1rem;
        }}
        
        p {{
            font-size: 1.1rem;
            margin-bottom: 2rem;
            opacity: 0.9;
        }}
        
        .retry-button {{
            background: rgba(255, 255, 255, 0.2);
            border: 2px solid rgba(255, 255, 255, 0.3);
            color: white;
            padding: 1rem 2rem;
            font-size: 1rem;
            border-radius: 50px;
            cursor: pointer;
            transition: all 0.3s ease;
        }}
        
        .retry-button:hover {{
            background: rgba(255, 255, 255, 0.3);
            transform: translateY(-2px);
        }}
        
        .features {{
            margin-top: 2rem;
            text-align: left;
        }}
        
        .feature {{
            margin-bottom: 1rem;
            opacity: 0.8;
        }}
        
        .feature::before {{
            content: "✓ ";
            color: #4CAF50;
            font-weight: bold;
        }}
    </style>
</head>
<body>
    <div class="offline-container">
        <div class="offline-icon">📱</div>
        <h1>You're Offline</h1>
        <p>Don't worry! You can still use {self.app_name} with limited functionality.</p>
        
        <div class="features">
            <div class="feature">View cached expenses</div>
            <div class="feature">Add new expenses (will sync when online)</div>
            <div class="feature">View offline reports</div>
            <div class="feature">Access budget information</div>
        </div>
        
        <button class="retry-button" onclick="window.location.reload()">
            Try Again
        </button>
    </div>
    
    <script>
        // Check connection status
        window.addEventListener('online', () => {{
            window.location.reload();
        }});
        
        // Auto-retry every 30 seconds
        setInterval(() => {{
            if (navigator.onLine) {{
                window.location.reload();
            }}
        }}, 30000);
    </script>
</body>
</html>
"""
        
        return offline_html
    
    def create_pwa_meta_tags(self) -> str:
        """Create PWA meta tags for HTML head"""
        meta_tags = f"""
<!-- PWA Meta Tags -->
<meta name="application-name" content="{self.app_name}">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="{self.app_short_name}">
<meta name="description" content="Personal Expense Tracker with advanced analytics and AI insights">
<meta name="format-detection" content="telephone=no">
<meta name="mobile-web-app-capable" content="yes">
<meta name="msapplication-config" content="/browserconfig.xml">
<meta name="msapplication-TileColor" content="{self.theme_color}">
<meta name="msapplication-tap-highlight" content="no">
<meta name="theme-color" content="{self.theme_color}">

<!-- PWA Icons -->
<link rel="apple-touch-icon" href="/icons/icon-152x152.png">
<link rel="apple-touch-icon" sizes="152x152" href="/icons/icon-152x152.png">
<link rel="apple-touch-icon" sizes="180x180" href="/icons/icon-180x180.png">
<link rel="apple-touch-icon" sizes="167x167" href="/icons/icon-167x167.png">

<link rel="icon" type="image/png" sizes="32x32" href="/icons/icon-32x32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/icons/icon-16x16.png">
<link rel="manifest" href="/manifest.json">

<!-- PWA Splash Screens -->
<link rel="apple-touch-startup-image" href="/splash/iphone5_splash.png" media="(device-width: 320px) and (device-height: 568px) and (-webkit-device-pixel-ratio: 2)">
<link rel="apple-touch-startup-image" href="/splash/iphone6_splash.png" media="(device-width: 375px) and (device-height: 667px) and (-webkit-device-pixel-ratio: 2)">
<link rel="apple-touch-startup-image" href="/splash/iphoneplus_splash.png" media="(device-width: 414px) and (device-height: 736px) and (-webkit-device-pixel-ratio: 3)">
<link rel="apple-touch-startup-image" href="/splash/iphonex_splash.png" media="(device-width: 375px) and (device-height: 812px) and (-webkit-device-pixel-ratio: 3)">
<link rel="apple-touch-startup-image" href="/splash/ipad_splash.png" media="(device-width: 768px) and (device-height: 1024px) and (-webkit-device-pixel-ratio: 2)">

<!-- PWA Registration Script -->
<script>
if ('serviceWorker' in navigator) {{
    window.addEventListener('load', () => {{
        navigator.serviceWorker.register('/sw.js')
            .then(registration => {{
                console.log('SW registered: ', registration);
            }})
            .catch(registrationError => {{
                console.log('SW registration failed: ', registrationError);
            }});
    }});
}}

// PWA Install Prompt
let deferredPrompt;
window.addEventListener('beforeinstallprompt', (e) => {{
    e.preventDefault();
    deferredPrompt = e;
    
    // Show install button
    const installButton = document.getElementById('install-button');
    if (installButton) {{
        installButton.style.display = 'block';
        installButton.addEventListener('click', () => {{
            deferredPrompt.prompt();
            deferredPrompt.userChoice.then((choiceResult) => {{
                if (choiceResult.outcome === 'accepted') {{
                    console.log('User accepted the install prompt');
                }} else {{
                    console.log('User dismissed the install prompt');
                }}
                deferredPrompt = null;
            }});
        }});
    }}
}});

// PWA Install Event
window.addEventListener('appinstalled', (evt) => {{
    console.log('PWA was installed');
    // Hide install button
    const installButton = document.getElementById('install-button');
    if (installButton) {{
        installButton.style.display = 'none';
    }}
}});
</script>
"""
        
        return meta_tags


def create_streamlit_pwa_integration():
    """Integrate PWA features with Streamlit app"""
    
    def add_pwa_meta_tags():
        """Add PWA meta tags to Streamlit app"""
        pwa_config = PWAConfigurator()
        meta_tags = pwa_config.create_pwa_meta_tags()
        
        # Add to Streamlit head
        st.markdown(meta_tags, unsafe_allow_html=True)
    
    def create_pwa_install_button():
        """Create PWA install button"""
        install_button_html = """
        <style>
        #install-button {
            display: none;
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 50px;
            padding: 12px 24px;
            font-size: 14px;
            font-weight: bold;
            cursor: pointer;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
            z-index: 1000;
            transition: all 0.3s ease;
        }
        
        #install-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(0, 0, 0, 0.4);
        }
        
        #install-button::before {
            content: "📱 ";
        }
        </style>
        
        <button id="install-button">Install App</button>
        """
        
        st.markdown(install_button_html, unsafe_allow_html=True)
    
    def create_pwa_status_indicator():
        """Create PWA status indicator"""
        status_html = """
        <div id="pwa-status" style="
            position: fixed;
            top: 10px;
            right: 10px;
            background: rgba(0, 0, 0, 0.8);
            color: white;
            padding: 8px 12px;
            border-radius: 20px;
            font-size: 12px;
            z-index: 1000;
            display: none;
        ">
            <span id="status-text">Online</span>
        </div>
        
        <script>
        // Update PWA status
        function updatePWAStatus() {
            const statusDiv = document.getElementById('pwa-status');
            const statusText = document.getElementById('status-text');
            
            if (navigator.onLine) {
                statusText.textContent = 'Online';
                statusDiv.style.background = 'rgba(76, 175, 80, 0.8)';
            } else {
                statusText.textContent = 'Offline';
                statusDiv.style.background = 'rgba(244, 67, 54, 0.8)';
            }
            
            statusDiv.style.display = 'block';
        }
        
        // Listen for online/offline events
        window.addEventListener('online', updatePWAStatus);
        window.addEventListener('offline', updatePWAStatus);
        
        // Initial status check
        updatePWAStatus();
        </script>
        """
        
        st.markdown(status_html, unsafe_allow_html=True)
    
    return {
        'add_meta_tags': add_pwa_meta_tags,
        'create_install_button': create_pwa_install_button,
        'create_status_indicator': create_pwa_status_indicator
    }


def create_deployment_guide():
    """Create comprehensive deployment guide"""
    
    guide_content = """
# 🚀 Expense Tracker PWA Deployment Guide

## 📱 Progressive Web App (PWA) Setup

### 1. Generate PWA Files

Run the following Python script to generate all PWA files:

```python
from pwa_config import PWAConfigurator
import json
import os

# Create PWA configurator
pwa = PWAConfigurator()

# Generate manifest.json
manifest = pwa.create_app_manifest()
with open('manifest.json', 'w') as f:
    json.dump(manifest, f, indent=2)

# Generate service worker
sw_content = pwa.create_service_worker()
with open('sw.js', 'w') as f:
    f.write(sw_content)

# Generate offline page
offline_html = pwa.create_offline_page()
with open('offline.html', 'w') as f:
    f.write(offline_html)
```

### 2. Create App Icons

Generate app icons in the following sizes:
- 16x16, 32x32 (favicon)
- 72x72, 96x96, 128x128, 144x144, 152x152
- 192x192, 384x384, 512x512 (PWA icons)
- 180x180 (Apple touch icon)

Place all icons in `/icons/` directory.

### 3. Integrate with Streamlit

Add PWA features to your Streamlit app:

```python
import streamlit as st
from pwa_config import create_streamlit_pwa_integration

# Get PWA integration functions
pwa_integration = create_streamlit_pwa_integration()

# Add PWA meta tags
pwa_integration['add_meta_tags']()

# Add install button
pwa_integration['create_install_button']()

# Add status indicator
pwa_integration['create_status_indicator']()
```

## 🌐 Deployment Options

### Option 1: Local Network Access

#### Using ngrok (Recommended for testing)

1. Install ngrok:
```bash
# Download from https://ngrok.com/download
# Or use package manager
brew install ngrok  # macOS
choco install ngrok  # Windows
```

2. Run your Streamlit app:
```bash
streamlit run streamlit_mobile_optimized.py --server.port 8501
```

3. Expose with ngrok:
```bash
ngrok http 8501
```

4. Access from mobile devices using the ngrok URL.

#### Using local IP

1. Find your local IP:
```bash
# Windows
ipconfig
# macOS/Linux
ifconfig
```

2. Run Streamlit with host binding:
```bash
streamlit run streamlit_mobile_optimized.py --server.address 0.0.0.0 --server.port 8501
```

3. Access from mobile: `http://YOUR_IP:8501`

### Option 2: Cloud Deployment

#### Heroku Deployment

1. Create `Procfile`:
```
web: streamlit run streamlit_mobile_optimized.py --server.port=$PORT --server.address=0.0.0.0
```

2. Create `requirements.txt`:
```
streamlit==1.28.1
pandas==2.1.3
plotly==5.17.0
numpy==1.24.3
scikit-learn==1.3.2
pytesseract==0.3.10
Pillow==10.1.0
opencv-python==4.8.1.78
requests==2.31.0
```

3. Create `setup.sh`:
```bash
mkdir -p ~/.streamlit/
echo "[server]" > ~/.streamlit/config.toml
echo "headless = true" >> ~/.streamlit/config.toml
echo "port = $PORT" >> ~/.streamlit/config.toml
echo "enableCORS = false" >> ~/.streamlit/config.toml
```

4. Deploy:
```bash
git init
git add .
git commit -m "Initial commit"
heroku create your-expense-tracker
git push heroku main
```

#### Railway Deployment

1. Connect GitHub repository to Railway
2. Add environment variables if needed
3. Deploy automatically on push

#### Render Deployment

1. Create new Web Service
2. Connect GitHub repository
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `streamlit run streamlit_mobile_optimized.py --server.port=$PORT --server.address=0.0.0.0`

### Option 3: Docker Deployment

1. Create `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

ENTRYPOINT ["streamlit", "run", "streamlit_mobile_optimized.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

2. Create `docker-compose.yml`:
```yaml
version: '3.8'
services:
  expense-tracker:
    build: .
    ports:
      - "8501:8501"
    volumes:
      - ./data:/app/data
    environment:
      - PYTHONUNBUFFERED=1
```

3. Deploy:
```bash
docker-compose up -d
```

## 📱 Mobile Optimization

### 1. Responsive Design

Ensure your Streamlit app uses responsive components:

```python
# Use columns for mobile layout
col1, col2 = st.columns(2)

# Use expandable sections
with st.expander("Mobile Menu"):
    st.write("Mobile-optimized content")

# Use mobile-friendly input types
st.date_input("Date", key="mobile_date")
st.number_input("Amount", key="mobile_amount")
```

### 2. Touch-Friendly Interface

```python
# Large buttons for mobile
st.button("Add Expense", use_container_width=True, type="primary")

# Mobile-optimized selectors
st.selectbox("Category", categories, key="mobile_category")

# Touch-friendly sliders
st.slider("Amount Range", 0, 1000, (0, 100), key="mobile_slider")
```

### 3. Mobile Navigation

```python
# Bottom navigation for mobile
st.markdown("""
<style>
.mobile-nav {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    background: white;
    border-top: 1px solid #e0e0e0;
    padding: 0.5rem;
    z-index: 1000;
    display: flex;
    justify-content: space-around;
}
</style>
""", unsafe_allow_html=True)
```

## 🔧 Configuration Files

### Streamlit Config (`~/.streamlit/config.toml`)

```toml
[server]
headless = true
port = 8501
enableCORS = false
enableXsrfProtection = false

[browser]
gatherUsageStats = false

[theme]
primaryColor = "#2563eb"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
```

### Nginx Configuration (for production)

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
    
    # PWA static files
    location /icons/ {
        alias /path/to/your/app/icons/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    location /manifest.json {
        alias /path/to/your/app/manifest.json;
        add_header Content-Type application/manifest+json;
    }
    
    location /sw.js {
        alias /path/to/your/app/sw.js;
        add_header Content-Type application/javascript;
    }
}
```

## 🚀 Performance Optimization

### 1. Caching

```python
# Use Streamlit caching
@st.cache_data
def load_expense_data():
    return db.get_expenses()

@st.cache_resource
def get_ai_analyzer():
    return ExpenseAnalyzer(db)
```

### 2. Lazy Loading

```python
# Load data only when needed
if st.checkbox("Load Reports"):
    report_data = load_report_data()
    st.dataframe(report_data)
```

### 3. Image Optimization

```python
# Optimize images for mobile
def optimize_image(image_path, max_width=800):
    img = Image.open(image_path)
    if img.width > max_width:
        ratio = max_width / img.width
        new_height = int(img.height * ratio)
        img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
    return img
```

## 🔒 Security Considerations

### 1. HTTPS

Ensure your PWA is served over HTTPS:
- Use Let's Encrypt for free SSL certificates
- Configure redirects from HTTP to HTTPS
- Update manifest.json with HTTPS URLs

### 2. Data Protection

```python
# Encrypt sensitive data
import cryptography.fernet

def encrypt_data(data, key):
    f = Fernet(key)
    return f.encrypt(data.encode())

def decrypt_data(encrypted_data, key):
    f = Fernet(key)
    return f.decrypt(encrypted_data).decode()
```

### 3. Input Validation

```python
# Validate all inputs
def validate_expense_data(amount, date, description):
    if amount <= 0:
        raise ValueError("Amount must be positive")
    
    if not isinstance(date, str) or len(date) != 10:
        raise ValueError("Invalid date format")
    
    if len(description) > 500:
        raise ValueError("Description too long")
    
    return True
```

## 📊 Monitoring and Analytics

### 1. Error Tracking

```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

# Log errors
try:
    # Your code here
    pass
except Exception as e:
    logging.error(f"Error occurred: {e}")
```

### 2. Performance Monitoring

```python
import time

def monitor_performance(func):
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        logging.info(f"{func.__name__} took {end_time - start_time:.2f} seconds")
        return result
    
    return wrapper
```

## 🎯 Testing

### 1. Mobile Testing

- Test on actual devices (iOS Safari, Chrome Android)
- Use browser dev tools mobile simulation
- Test offline functionality
- Verify PWA installation

### 2. Performance Testing

```python
# Load testing with locust
from locust import HttpUser, task

class ExpenseTrackerUser(HttpUser):
    @task
    def load_dashboard(self):
        self.client.get("/")
    
    @task
    def add_expense(self):
        self.client.post("/api/expenses", json={
            "amount": 25.50,
            "category": "Food",
            "description": "Test expense"
        })
```

## 🚀 Launch Checklist

- [ ] PWA manifest.json configured
- [ ] Service worker implemented
- [ ] App icons generated
- [ ] HTTPS enabled
- [ ] Mobile-responsive design
- [ ] Offline functionality tested
- [ ] Performance optimized
- [ ] Security measures in place
- [ ] Error handling implemented
- [ ] Analytics configured
- [ ] Backup strategy in place

## 📞 Support

For issues and questions:
1. Check the logs in your deployment platform
2. Test locally first
3. Verify PWA requirements
4. Check browser compatibility
5. Monitor performance metrics

Your Expense Tracker PWA is now ready for mobile deployment! 🎉
"""
    
    return guide_content


def generate_all_pwa_files():
    """Generate all PWA files and configuration"""
    import json
    import os
    
    # Create directories
    os.makedirs('icons', exist_ok=True)
    os.makedirs('screenshots', exist_ok=True)
    os.makedirs('splash', exist_ok=True)
    
    # Create PWA configurator
    pwa = PWAConfigurator()
    
    # Generate manifest.json
    manifest = pwa.create_app_manifest()
    with open('manifest.json', 'w') as f:
        json.dump(manifest, f, indent=2)
    
    # Generate service worker
    sw_content = pwa.create_service_worker()
    with open('sw.js', 'w') as f:
        f.write(sw_content)
    
    # Generate offline page
    offline_html = pwa.create_offline_page()
    with open('offline.html', 'w') as f:
        f.write(offline_html)
    
    # Generate deployment guide
    guide = create_deployment_guide()
    with open('PWA_DEPLOYMENT_GUIDE.md', 'w') as f:
        f.write(guide)
    
    # Generate PWA integration example
    integration_example = """
# PWA Integration Example for Streamlit

import streamlit as st
from pwa_config import create_streamlit_pwa_integration

# Initialize PWA integration
pwa_integration = create_streamlit_pwa_integration()

def main():
    # Add PWA meta tags
    pwa_integration['add_meta_tags']()
    
    # Add PWA install button
    pwa_integration['create_install_button']()
    
    # Add PWA status indicator
    pwa_integration['create_status_indicator']()
    
    # Your app content here
    st.title("💰 Expense Tracker PWA")
    
    # Add your existing app code here
    # ...

if __name__ == "__main__":
    main()
"""
    
    with open('pwa_integration_example.py', 'w') as f:
        f.write(integration_example)
    
    print("✅ PWA files generated successfully!")
    print("📁 Files created:")
    print("  - manifest.json")
    print("  - sw.js")
    print("  - offline.html")
    print("  - PWA_DEPLOYMENT_GUIDE.md")
    print("  - pwa_integration_example.py")
    print("\n📱 Next steps:")
    print("  1. Generate app icons (see guide)")
    print("  2. Integrate with your Streamlit app")
    print("  3. Deploy to your chosen platform")
    print("  4. Test on mobile devices")


if __name__ == "__main__":
    generate_all_pwa_files()
