# 🚗 Car Price Predictor - Enhanced Version

## ✨ What's New

### 🎨 Modern UI Design
- **Beautiful gradient backgrounds** with car-themed styling
- **Smooth animations** and transitions between pages
- **Responsive design** that works on all devices
- **Modern fonts** (Poppins) for better readability
- **Interactive form elements** with hover effects

### 🔇 Reduced Terminal Noise
- Suppressed TensorFlow warnings and info messages
- Cleaner console output during development

### 🎯 Enhanced User Experience
- **Loading animations** when submitting forms
- **Confetti effects** on successful predictions
- **Smooth page transitions** between form and results
- **Better form validation** and user feedback

## 🖼️ Adding Your Background Image

### Option 1: Static Folder (Recommended)
1. Copy your background image to the `static/` folder
2. Rename it to `background.jpg`
3. The app will automatically detect and use it!

### Option 2: Desktop Folder
The app automatically tries to load background images from:
- `C:\Users\Admin\Desktop\background.jpg`
- `C:\Users\Admin\Desktop\wallpaper.jpg`
- `C:\Users\Admin\Desktop\bg.jpg`
- `C:\Users\Admin\Desktop\car.jpg`
- `C:\Users\Admin\Desktop\cars.jpg`

### Option 3: Manual Override
Edit `static/background.js` and modify the static image path if you want to use a different filename.

## 🚀 How to Run

1. Make sure all dependencies are installed
2. Run the app: `python app.py`
3. Open `http://127.0.0.1:5000` in your browser

## 📁 Project Structure
```
ML_CEP_GUI/
├── app.py                 # Main Flask application
├── model_1.h5            # Trained ANN model
├── scaler.pkl            # Data scaler
├── feature_columns.json  # Feature column names
├── transmission_map.json # Transmission type mapping
├── mean_price_per_cc.txt # Mean price per cc data
├── static/
│   ├── styles.css        # Modern CSS styling
│   └── background.js     # Background image loader
└── templates/
    ├── index.html        # Main prediction form
    └── result.html       # Prediction results page
```

## 🎨 Customization

### Colors
Edit `static/styles.css` to change colors:
- Primary blue: `#3498db`
- Accent red: `#e74c3c`
- Success green: `#2ecc71`

### Fonts
The app uses Google Fonts (Poppins). You can change this in the HTML templates.

### Animations
All animations are defined in `static/styles.css`. Modify the `@keyframes` rules to customize transitions.

## 🔧 Troubleshooting

### Background Image Not Loading
- Due to browser security, local file access may be blocked
- Copy your image to the `static/` folder instead
- Use an online image URL if needed

### Performance Issues
- The model loading may take time on first run
- TensorFlow warnings are now suppressed but may still appear briefly

## 📞 Support

If you encounter any issues, check the browser console for error messages and ensure all required files are present in the project directory.