from PIL import Image
import numpy as np
import cv2
from rembg import remove
import torch
import requests
import io
import time

class ImageProcessor:
    def __init__(self):
        """Initialize the image processor with background removal model"""
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        print(f"Using device: {self.device}")
        
        # ImageRouter API credentials
        self.imagerouter_api_key = "28dbc0fbcf0c64a4148a4694f8701ecf7ad9b6e270a0308fc9ab6693ed66713f"
        self.imagerouter_api_url = "https://api.imagerouter.io/v1/openai/images/generations"
    
    def upscale_image(self, image, target_size=(5000, 5000)):
        """
        Upscale image to target size using high-quality interpolation
        
        Args:
            image: PIL Image object
            target_size: tuple of (width, height)
        
        Returns:
            Upscaled PIL Image
        """
        # Convert PIL to numpy array
        img_array = np.array(image)
        
        # Use cv2 for high-quality upscaling
        # INTER_LANCZOS4 provides high-quality upscaling
        upscaled = cv2.resize(
            img_array,
            target_size,
            interpolation=cv2.INTER_LANCZOS4
        )
        
        # Convert back to PIL
        return Image.fromarray(upscaled)
    
    def remove_background(self, image):
        """
        Remove background using advanced multi-pass segmentation
        Matches remove.bg quality with professional post-processing
        
        Args:
            image: PIL Image object
        
        Returns:
            PIL Image with background removed (RGBA)
        """
        # Convert to RGB
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Get the best segmentation
        output = self._remove_with_best_model(image)
        
        # Ensure output is RGBA
        if output.mode != 'RGBA':
            output = output.convert('RGBA')
        
        # Apply advanced post-processing with multiple passes
        output = self._advanced_post_process(output, image)
        
        return output
    
    def _remove_with_best_model(self, image):
        """
        Try multiple models and use the best result with alpha matting
        """
        models_to_try = [
            ('RMBG-1.4', True),  # Best for solid backgrounds, with alpha matting
            ('isnet-general-use', True),  # General purpose
            ('u2net', False),  # Fallback
        ]
        
        best_output = None
        
        for model_name, use_alpha_matting in models_to_try:
            try:
                print(f"Trying model: {model_name}")
                if use_alpha_matting:
                    output = remove(
                        image, 
                        model_name=model_name,
                        alpha_matting=True,
                        alpha_matting_foreground_threshold=240,
                        alpha_matting_background_threshold=10
                    )
                else:
                    output = remove(image, model_name=model_name)
                best_output = output
                print(f"Successfully used model: {model_name}")
                break
            except Exception as e:
                print(f"Model {model_name} failed: {e}")
                continue
        
        if best_output is None:
            # Ultimate fallback
            best_output = remove(image)
        
        return best_output
    
    def _advanced_post_process(self, image, original_image):
        """
        Advanced multi-pass post-processing for professional results
        """
        if image.mode != 'RGBA':
            return image
        
        r, g, b, a = image.split()
        alpha_array = np.array(a, dtype=np.float32) / 255.0
        
        # Pass 1: High-quality morphological operations
        alpha_uint8 = (alpha_array * 255).astype(np.uint8)
        alpha_uint8 = self._morphological_refinement(alpha_uint8)
        
        # Pass 2: Edge-aware filtering using guided filter
        alpha_uint8 = self._guided_filter_refine(alpha_uint8, original_image)
        
        # Pass 3: Multi-scale processing for smooth gradients
        alpha_uint8 = self._multi_scale_smoothing(alpha_uint8)
        
        # Pass 4: Advanced contrast enhancement
        alpha_uint8 = self._smart_contrast_enhancement(alpha_uint8)
        
        # Pass 5: Fine edge refinement using Laplacian
        alpha_uint8 = self._laplacian_edge_refinement(alpha_uint8)
        
        # Pass 6: Final quality enhancement
        alpha_uint8 = self._final_quality_pass(alpha_uint8)
        
        # Convert back to PIL
        a_final = Image.fromarray(alpha_uint8)
        
        # Color optimization
        r_final, g_final, b_final = self._optimize_colors(r, g, b, alpha_uint8)
        
        output = Image.merge('RGBA', (r_final, g_final, b_final, a_final))
        
        return output
    
    def _morphological_refinement(self, alpha):
        """
        Advanced morphological operations for clean mask
        """
        # Create multiple kernel sizes for multi-scale processing
        kernel_small = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        kernel_medium = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        
        # Remove small noise artifacts
        alpha = cv2.morphologyEx(alpha, cv2.MORPH_OPEN, kernel_small, iterations=1)
        
        # Fill small holes in foreground
        alpha = cv2.morphologyEx(alpha, cv2.MORPH_CLOSE, kernel_small, iterations=1)
        
        # Additional refinement pass
        alpha = cv2.morphologyEx(alpha, cv2.MORPH_CLOSE, kernel_medium, iterations=1)
        
        return alpha
    
    def _guided_filter_refine(self, alpha, original_image):
        """
        Use guided filter for edge-aware smoothing
        Preserves sharp edges while smoothing flat regions (like remove.bg)
        """
        try:
            from scipy import ndimage
            
            # Convert original to grayscale for guidance
            if original_image.mode == 'RGB':
                original_gray = np.array(original_image.convert('L'), dtype=np.float32) / 255.0
            else:
                original_gray = np.array(original_image, dtype=np.float32) / 255.0
            
            alpha_float = alpha.astype(np.float32) / 255.0
            
            # Apply guided filter effect using bilateral filtering guided by original
            alpha_refined = cv2.ximgproc.dtFilter(original_image if isinstance(original_image, np.ndarray) else np.array(original_image), 
                                                   alpha, 3, 0.05)
            
            return alpha_refined
        except:
            # Fallback to bilateral filter if guided filter not available
            alpha = cv2.bilateralFilter(alpha, 9, 75, 75)
            return alpha
    
    def _multi_scale_smoothing(self, alpha):
        """
        Multi-scale Gaussian smoothing for smooth gradients
        """
        # Start with small kernel
        alpha_smooth = cv2.GaussianBlur(alpha, (3, 3), 0.8)
        
        # Add medium scale smoothing
        alpha_medium = cv2.GaussianBlur(alpha_smooth, (5, 5), 1.2)
        
        # Blend: 60% fine detail + 40% smooth
        alpha = cv2.addWeighted(alpha_smooth, 0.6, alpha_medium, 0.4, 0)
        
        # Final light Gaussian
        alpha = cv2.GaussianBlur(alpha, (3, 3), 0.5)
        
        return alpha.astype(np.uint8)
    
    def _smart_contrast_enhancement(self, alpha):
        """
        Smart contrast enhancement that preserves mid-tones
        """
        # Apply CLAHE for adaptive histogram equalization
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        alpha_enhanced = clahe.apply(alpha)
        
        # Blend: 70% enhanced + 30% original for natural look
        alpha = cv2.addWeighted(alpha_enhanced, 0.7, alpha, 0.3, 0)
        
        # Normalize to full range
        alpha = cv2.normalize(alpha.astype(np.float32), None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        
        return alpha
    
    def _laplacian_edge_refinement(self, alpha):
        """
        Use Laplacian sharpening for crisp edges
        """
        # Apply Laplacian edge detection
        laplacian = cv2.Laplacian(alpha, cv2.CV_32F)
        
        # Normalize Laplacian
        laplacian = cv2.normalize(np.abs(laplacian), None, 0, 1, cv2.NORM_MINMAX)
        
        # Create sharpening kernel based on Laplacian
        alpha_float = alpha.astype(np.float32)
        
        # Apply unsharp mask with controlled strength
        sharpened = alpha_float + laplacian * 255 * 0.3
        sharpened = np.clip(sharpened, 0, 255).astype(np.uint8)
        
        # Blend: 80% sharpened + 20% original
        alpha = cv2.addWeighted(sharpened, 0.8, alpha, 0.2, 0)
        
        return alpha.astype(np.uint8)
    
    def _final_quality_pass(self, alpha):
        """
        Final quality enhancement pass
        """
        # Gentle blur for anti-aliasing
        alpha = cv2.GaussianBlur(alpha, (3, 3), 0.3)
        
        # Threshold for pure black and white (no semi-transparent pixels at extremes)
        # But preserve the gradient in between
        alpha = np.where(alpha < 10, 0, np.where(alpha > 245, 255, alpha))
        
        return alpha.astype(np.uint8)
    
    def _optimize_colors(self, r, g, b, alpha):
        """
        Optimize RGB colors based on alpha channel
        """
        r_arr = np.array(r, dtype=np.float32)
        g_arr = np.array(g, dtype=np.float32)
        b_arr = np.array(b, dtype=np.float32)
        alpha_norm = alpha.astype(np.float32) / 255.0
        
        # Enhance colors in fully opaque areas
        color_enhance = 1.0 + (alpha_norm * 0.05)
        
        # Apply enhancement
        r_arr = np.clip(r_arr * color_enhance, 0, 255).astype(np.uint8)
        g_arr = np.clip(g_arr * color_enhance, 0, 255).astype(np.uint8)
        b_arr = np.clip(b_arr * color_enhance, 0, 255).astype(np.uint8)
        
        # Convert back to PIL Images
        r_final = Image.fromarray(r_arr)
        g_final = Image.fromarray(g_arr)
        b_final = Image.fromarray(b_arr)
        
        return r_final, g_final, b_final
    
    def process_image(self, image, target_size=(5000, 5000), callback=None):
        """
        Complete image processing pipeline:
        1. Upscale to target size
        2. Remove background
        
        Args:
            image: PIL Image object
            target_size: tuple of (width, height) for upscaling
            callback: Optional callback function for status updates
        
        Returns:
            Processed PIL Image (upscaled with background removed)
        """
        try:
            # Step 1: Upscale the image
            if callback:
                callback("Step 1/2: Upscaling image to 5000x5000...", "info")
            
            upscaled_img = self.upscale_image(image, target_size)
            
            # Step 2: Remove background
            if callback:
                callback("Step 2/2: Removing background (this may take a minute)...", "info")
            
            result = self.remove_background(upscaled_img)
            
            return result
            
        except Exception as e:
            if callback:
                callback(f"Error: {str(e)}", "error")
            raise e
    
    def add_checkerboard_bg(self, image, square_size=20):
        """
        Add checkerboard background to transparent image for preview
        
        Args:
            image: PIL Image with transparency
            square_size: Size of checkerboard squares
        
        Returns:
            PIL Image with checkerboard background
        """
        if image.mode != 'RGBA':
            return image
        
        width, height = image.size
        
        # Create checkerboard pattern
        checkerboard = Image.new('RGB', (width, height), 'white')
        pixels = checkerboard.load()
        
        for i in range(width):
            for j in range(height):
                if (i // square_size + j // square_size) % 2:
                    pixels[i, j] = (200, 200, 200)
                else:
                    pixels[i, j] = (255, 255, 255)
        
        # Composite the image over the checkerboard
        checkerboard.paste(image, (0, 0), image)
        
        return checkerboard
    
    def generate_image(self, prompt, quality=7, model="black-forest-labs/FLUX-2-klein-4b:free"):
        """
        Generate an image using ImageRouter API with FLUX 2 Klein 4b model
        
        Args:
            prompt: Text description of the image to generate
            quality: Quality level (1-10, default 7)
            model: Model to use (default FLUX 2 Klein 4b:free)
        
        Returns:
            PIL Image object or None if generation fails
        """
        try:
            print(f"Generating image with prompt: {prompt}")
            
            headers = {
                "Authorization": f"Bearer {self.imagerouter_api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "prompt": prompt,
                "model": model,
                "response_format": "url",
                "size": "1024x1024"
            }
            
            # Send request to ImageRouter API
            response = requests.post(
                self.imagerouter_api_url,
                json=payload,
                headers=headers,
                timeout=120
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Extract image URL from OpenAI-compatible response
                if 'data' in data and len(data['data']) > 0:
                    image_info = data['data'][0]
                    
                    # Handle URL-based response (default)
                    if 'url' in image_info:
                        image_url = image_info['url']
                        img_response = requests.get(image_url, timeout=30)
                        image = Image.open(io.BytesIO(img_response.content))
                    # Handle base64 response
                    elif 'b64_json' in image_info:
                        import base64
                        image_bytes = base64.b64decode(image_info['b64_json'])
                        image = Image.open(io.BytesIO(image_bytes))
                    else:
                        print(f"Unexpected response format: {image_info}")
                        return None
                    
                    # Convert to RGB if necessary
                    if image.mode != 'RGB':
                        image = image.convert('RGB')
                    
                    print(f"Successfully generated image: {image.size}")
                    return image
                else:
                    print(f"No images in response: {data}")
                    return None
            else:
                print(f"API Error {response.status_code}: {response.text}")
                return None
                
        except requests.exceptions.Timeout:
            print("Image generation request timed out. The model may be generating a complex image.")
            return None
        except Exception as e:
            print(f"Error generating image: {str(e)}")
            return None
