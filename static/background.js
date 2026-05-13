// Background Image Loader
document.addEventListener('DOMContentLoaded', function() {
    // Function to load background image from static folder or desktop
    function loadBackgroundImage() {
        // First, try to load from static folder (Flask served)
        const staticImage = '/static/background.jpg';
        const img = new Image();

        img.onload = function() {
            // If static image loads successfully, set it as background
            document.body.style.background = `linear-gradient(rgba(0, 0, 0, 0.5), rgba(0, 0, 0, 0.5)), url('${staticImage}')`;
            document.body.style.backgroundSize = 'cover';
            document.body.style.backgroundPosition = 'center';
            document.body.style.backgroundAttachment = 'fixed';
            console.log('Background image loaded from static folder:', staticImage);
        };

        img.onerror = function() {
            // If static image fails, try desktop locations
            const possiblePaths = [
                'file:///C:/Users/Admin/Desktop/background.jpg',
                'file:///C:/Users/Admin/Desktop/wallpaper.jpg',
                'file:///C:/Users/Admin/Desktop/bg.jpg',
                'file:///C:/Users/Admin/Desktop/car.jpg',
                'file:///C:/Users/Admin/Desktop/cars.jpg'
            ];

            // Test each desktop path
            for (const path of possiblePaths) {
                const desktopImg = new Image();
                desktopImg.onload = function() {
                    // If desktop image loads successfully, set it as background
                    document.body.style.background = `linear-gradient(rgba(0, 0, 0, 0.5), rgba(0, 0, 0, 0.5)), url('${path}')`;
                    document.body.style.backgroundSize = 'cover';
                    document.body.style.backgroundPosition = 'center';
                    document.body.style.backgroundAttachment = 'fixed';
                    console.log('Background image loaded from desktop:', path);
                    break;
                };
                desktopImg.src = path;
            }
        };

        img.src = staticImage;
    }

    // Load background image on page load
    loadBackgroundImage();

    // Alternative: You can manually set your background image by uncommenting and modifying this line:
    // document.body.style.background = "linear-gradient(rgba(0, 0, 0, 0.5), rgba(0, 0, 0, 0.5)), url('file:///C:/Users/Admin/Desktop/YOUR_IMAGE_NAME.jpg')";

    // For security reasons, browsers may block local file access.
    // If you want to use a background image, you can:
    // 1. Copy your image to the static folder and use: url('{{ url_for('static', filename='your-image.jpg') }}')
    // 2. Use an online image URL
    // 3. Convert your image to base64 and embed it directly
});