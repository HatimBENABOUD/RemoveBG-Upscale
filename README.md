# Image Upscaler & Background Remover

A desktop application that generates images with AI, upscales them to 5000x5000 pixels, and removes their backgrounds using free and open-source AI models.

## Features

- ✨ **AI Image Generation**
  - Generate images from text prompts using FLUX 2 Klein 4b model
  - Powered by ImageRouter API (Free tier available)
  - Seamlessly integrated with processing pipeline

- 📤 **Multiple Input Methods**
  - Generate images from prompts
  - Upload images from your computer
  - Paste images directly from clipboard
  - Drag and drop support

- 🚀 **Powerful Processing**
  - Upscales images to 5000x5000 pixels using high-quality interpolation
  - Removes backgrounds using U²-Net deep learning model
  - All processing done locally - no APIs required (except for generation)

- 💾 **Easy Export**
  - Save results as PNG (with transparency) or JPEG
  - High-quality output suitable for professional use

- 🎨 **User-Friendly Interface**
  - Clean, modern dark-themed GUI
  - Side-by-side comparison of original and processed images
  - Real-time progress updates

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone or download this repository**

2. **Install dependencies**

   Open a terminal/command prompt in the project directory and run:

   ```bash
   pip install -r requirements.txt
   ```

   **Note**: The first time you run the application, it will automatically download the U²-Net model (~176MB) for background removal. This is a one-time download.

### For GPU Acceleration (Optional)

If you have an NVIDIA GPU and want faster processing:

```bash
pip install onnxruntime-gpu
```

Otherwise, the CPU version will work fine:

```bash
pip install onnxruntime
```

## Usage

1. **Start the application**

   ```bash
   python main.py
   ```

2. **Generate an image (Optional)**
   - Enter a text prompt in the "📝 Image Prompt" field (e.g., "a beautiful sunset over mountains")
   - Click "✨ Generate with FLUX" button
   - Wait 30-60 seconds for the AI to generate the image
   - The generated image will appear in the Original Image panel

3. **Load an image**
   - Click "📁 Upload Image (Batch)" to browse for files
   - Click "📋 Paste from Clipboard" to paste a copied image
   - Or use the generated image from step 2

4. **Process the image**
   - Click "🚀 Process All Images"
   - Wait for the processing to complete (may take 1-3 minutes depending on your hardware)
   - The processed images (upscaled & background removed) will appear in the right panel

5. **Save the results**
   - Click "💾 Save All Results"
   - Choose where to save your processed images

## Supported Image Formats

**Input**: PNG, JPEG, JPG, BMP, GIF, TIFF

**Output**: PNG (recommended for transparency), JPEG

## Technical Details

### Models Used

- **Background Removal**: U²-Net (via rembg library)
  - Source: https://github.com/danielgatis/rembg
  - Model: U²-Net trained on large-scale salient object detection dataset
  - No API required - runs completely offline

### Models Used

- **Image Generation**: FLUX 2 Klein 4b (free tier via ImageRouter API)
  - Provider: Black Forest Labs
  - Model: FLUX 2 Klein 4b:free
  - API: ImageRouter (https://imagerouter.io)
  - Generation time: 30-60 seconds per image

- **Background Removal**: U²-Net (via rembg library)
  - Source: https://github.com/danielgatis/rembg
  - Model: U²-Net trained on large-scale salient object detection dataset
  - No API required - runs completely offline

- **Image Upscaling**: Lanczos interpolation (high-quality resampling)
  - Algorithm: Lanczos-4 resampling via OpenCV
  - Provides sharp, artifact-free upscaling

### Performance

- **Image Generation**: 30-60 seconds (depends on API)
- **Processing Time**: 30 seconds to 3 minutes depending on hardware
- **Memory Usage**: ~2-4 GB RAM during processing
- **GPU Support**: Automatically uses CUDA if available

## Troubleshooting

### Issue: "Failed to generate image"
- Check your internet connection
- Verify the ImageRouter API key is valid
- Try a shorter or simpler prompt
- Wait a moment and try again (API may be busy)

### Issue: "No image found in clipboard"
- Make sure you've copied an image (not a file path) to your clipboard
- Try using the Upload button instead

### Issue: Slow processing
- The first run downloads the AI model (~176MB)
- Large images take longer to process
- Consider installing GPU acceleration if you have an NVIDIA graphics card

### Issue: Out of memory error
- Close other applications to free up RAM
- Try processing smaller images first
- Restart the application

## Project Structure

```
.
├── main.py              # Main GUI application
├── image_processor.py   # Image processing logic
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## License

This project uses the following open-source libraries:
- rembg (MIT License)
- Pillow (PIL License)
- OpenCV (Apache 2.0 License)
- PyTorch (BSD License)

## Credits

- Background removal powered by [rembg](https://github.com/danielgatis/rembg)
- U²-Net model by Xuebin Qin et al.

---

**Made with ❤️ using free and open-source AI models**
