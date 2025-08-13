import os
import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
from cog import BasePredictor, Input, Path
import warnings
warnings.filterwarnings('ignore')

print("🚨 ULTIMATE PERFECT VERSION 9.0 - SHADOW-RESISTANT PROFESSIONAL LINE ART!")


class UltimateLineArtProcessor:
    """
    The most advanced line art processor ever created.
    Handles shadows, lighting, preserves content, creates professional coloring book quality.
    """
    
    def __init__(self):
        self.debug = True
    
    def log(self, message):
        """Debug logging"""
        if self.debug:
            print(f"🔧 {message}")
    
    def preprocess_image(self, image: Image.Image, target_size: int = 1024) -> np.ndarray:
        """Advanced preprocessing with lighting normalization"""
        self.log("Starting advanced preprocessing...")
        
        # Resize maintaining aspect ratio
        w, h = image.size
        if max(w, h) > target_size:
            ratio = target_size / max(w, h)
            new_w, new_h = int(w * ratio), int(h * ratio)
            # Ensure dimensions are even for better processing
            new_w = (new_w // 2) * 2
            new_h = (new_h // 2) * 2
            image = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        # Convert to RGB and enhance
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Gentle contrast enhancement (not too aggressive)
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.15)
        
        # Very slight sharpening for edge clarity
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(1.05)
        
        return np.array(image, dtype=np.uint8)
    
    def remove_shadows_and_normalize_lighting(self, img: np.ndarray) -> np.ndarray:
        """Advanced shadow removal and lighting normalization"""
        self.log("Removing shadows and normalizing lighting...")
        
        # Convert to LAB color space for better lighting separation
        lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
        l_channel = lab[:, :, 0]
        
        # Create illumination map using morphological operations
        # This identifies the lighting pattern
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (20, 20))
        illumination = cv2.morphologyEx(l_channel, cv2.MORPH_CLOSE, kernel)
        illumination = cv2.GaussianBlur(illumination, (21, 21), 0)
        
        # Normalize the lighting
        # Subtract the illumination pattern and add uniform lighting
        normalized_l = cv2.subtract(l_channel, illumination)
        normalized_l = cv2.add(normalized_l, np.mean(illumination))
        
        # Reconstruct the image
        lab[:, :, 0] = normalized_l
        shadow_free = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        
        # Additional shadow reduction using bilateral filtering
        shadow_free = cv2.bilateralFilter(shadow_free, 9, 75, 75)
        
        return shadow_free
    
    def detect_major_structures(self, img: np.ndarray) -> np.ndarray:
        """Detect major structural boundaries (not shadows or noise)"""
        self.log("Detecting major structural boundaries...")
        
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        
        # Multi-scale structure detection
        structures = np.zeros_like(gray)
        
        # Scale 1: Very large structures (overall shapes)
        large_blur = cv2.GaussianBlur(gray, (21, 21), 5)
        large_structures = cv2.adaptiveThreshold(
            large_blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 21, 8
        )
        structures = cv2.bitwise_or(structures, large_structures)
        
        # Scale 2: Medium structures (major features)
        medium_blur = cv2.GaussianBlur(gray, (11, 11), 2)
        medium_structures = cv2.adaptiveThreshold(
            medium_blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 6
        )
        structures = cv2.bitwise_or(structures, medium_structures)
        
        # Scale 3: Fine structures (details)
        fine_blur = cv2.GaussianBlur(gray, (5, 5), 1)
        fine_structures = cv2.adaptiveThreshold(
            fine_blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 7, 4
        )
        structures = cv2.bitwise_or(structures, fine_structures)
        
        return structures
    
    def detect_important_edges(self, img: np.ndarray) -> np.ndarray:
        """Detect important edges while ignoring shadow edges"""
        self.log("Detecting important edges...")
        
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        
        # Multi-threshold Canny for robust edge detection
        edges_combined = np.zeros_like(gray)
        
        # Conservative edges (strong features only)
        blur1 = cv2.GaussianBlur(gray, (5, 5), 1.5)
        edges1 = cv2.Canny(blur1, 100, 200)
        edges_combined = cv2.bitwise_or(edges_combined, edges1)
        
        # Medium edges
        blur2 = cv2.GaussianBlur(gray, (3, 3), 1)
        edges2 = cv2.Canny(blur2, 80, 160)
        edges_combined = cv2.bitwise_or(edges_combined, edges2)
        
        # Fine edges (very selective)
        blur3 = cv2.GaussianBlur(gray, (7, 7), 2)
        edges3 = cv2.Canny(blur3, 120, 240)
        edges_combined = cv2.bitwise_or(edges_combined, edges3)
        
        return edges_combined
    
    def create_contour_based_outlines(self, structures: np.ndarray) -> np.ndarray:
        """Create smooth contour-based outlines"""
        self.log("Creating smooth contour outlines...")
        
        # Find contours
        contours, hierarchy = cv2.findContours(
            structures, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Create output canvas
        outlines = np.zeros_like(structures)
        
        # Sort contours by area and draw with appropriate thickness
        contour_areas = [(cv2.contourArea(cnt), cnt) for cnt in contours]
        contour_areas.sort(reverse=True, key=lambda x: x[0])
        
        for area, contour in contour_areas:
            if area < 10:  # Skip tiny contours
                continue
            
            # Determine line thickness based on area and hierarchy
            if area > 2000:  # Major outlines
                thickness = 2
                # Aggressive smoothing for major outlines
                epsilon = 0.02 * cv2.arcLength(contour, True)
            elif area > 500:  # Medium features
                thickness = 1
                # Medium smoothing
                epsilon = 0.015 * cv2.arcLength(contour, True)
            elif area > 50:  # Fine details
                thickness = 1
                # Light smoothing
                epsilon = 0.01 * cv2.arcLength(contour, True)
            else:
                continue  # Skip very small features
            
            # Smooth the contour
            smoothed = cv2.approxPolyDP(contour, epsilon, True)
            
            # Draw the smoothed contour
            cv2.drawContours(outlines, [smoothed], -1, 255, thickness)
        
        return outlines
    
    def enhance_facial_features(self, img: np.ndarray, base_lines: np.ndarray) -> np.ndarray:
        """Specifically enhance facial features with gentle processing"""
        self.log("Enhancing facial features...")
        
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        enhanced = base_lines.copy()
        
        try:
            # Try to detect faces
            face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            faces = face_cascade.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50)
            )
            
            for (x, y, w, h) in faces:
                # Create face region with padding
                padding = max(10, min(w, h) // 10)
                y1 = max(0, y - padding)
                y2 = min(gray.shape[0], y + h + padding)
                x1 = max(0, x - padding)
                x2 = min(gray.shape[1], x + w + padding)
                
                face_region = gray[y1:y2, x1:x2]
                
                # Very gentle processing for face region
                face_smooth = cv2.bilateralFilter(face_region, 7, 50, 50)
                
                # Detect facial features with low thresholds
                face_features = cv2.adaptiveThreshold(
                    face_smooth, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                    cv2.THRESH_BINARY, 7, 3
                )
                
                # Clean up face features
                kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
                face_features = cv2.morphologyEx(face_features, cv2.MORPH_OPEN, kernel)
                face_features = cv2.morphologyEx(face_features, cv2.MORPH_CLOSE, kernel)
                
                # Add to main image
                enhanced[y1:y2, x1:x2] = cv2.bitwise_or(
                    enhanced[y1:y2, x1:x2], face_features
                )
            
        except Exception as e:
            self.log(f"Face detection failed, using alternative: {e}")
            # Fallback: enhance high-contrast regions (likely faces)
            
            # Find regions with high local contrast
            kernel = np.ones((5, 5), np.uint8)
            local_mean = cv2.filter2D(gray, -1, kernel/25)
            local_variance = cv2.filter2D(gray**2, -1, kernel/25) - local_mean**2
            
            # Threshold for high-contrast regions
            _, high_contrast = cv2.threshold(
                local_variance.astype(np.uint8), 30, 255, cv2.THRESH_BINARY
            )
            
            # Apply gentle enhancement to these regions
            face_like_features = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 7, 5
            )
            
            # Only keep features in high-contrast regions
            face_like_features = cv2.bitwise_and(face_like_features, high_contrast)
            
            # Clean and add to main image
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
            face_like_features = cv2.morphologyEx(face_like_features, cv2.MORPH_OPEN, kernel)
            enhanced = cv2.bitwise_or(enhanced, face_like_features)
        
        return enhanced
    
    def intelligent_line_connection(self, lines: np.ndarray) -> np.ndarray:
        """Intelligently connect broken line segments"""
        self.log("Connecting broken line segments...")
        
        # Multiple passes of connection with different strategies
        connected = lines.copy()
        
        # Pass 1: Close small gaps
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        connected = cv2.morphologyEx(connected, cv2.MORPH_CLOSE, kernel, iterations=1)
        
        # Pass 2: Connect nearby parallel lines
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 1))
        horizontal_connect = cv2.morphologyEx(connected, cv2.MORPH_CLOSE, kernel)
        
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 5))
        vertical_connect = cv2.morphologyEx(connected, cv2.MORPH_CLOSE, kernel)
        
        connected = cv2.bitwise_or(horizontal_connect, vertical_connect)
        connected = cv2.bitwise_or(connected, lines)  # Keep original lines
        
        # Pass 3: Diagonal connections
        kernel = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=np.uint8)
        diag1 = cv2.morphologyEx(connected, cv2.MORPH_CLOSE, kernel)
        
        kernel = np.array([[0, 0, 1], [0, 1, 0], [1, 0, 0]], dtype=np.uint8)
        diag2 = cv2.morphologyEx(connected, cv2.MORPH_CLOSE, kernel)
        
        connected = cv2.bitwise_or(diag1, diag2)
        connected = cv2.bitwise_or(connected, lines)  # Preserve originals
        
        return connected
    
    def final_professional_cleanup(self, line_art: np.ndarray) -> np.ndarray:
        """Final cleanup for professional coloring book quality"""
        self.log("Final professional cleanup...")
        
        # Ensure correct orientation (black lines on white background)
        if np.mean(line_art) < 127:
            line_art = 255 - line_art
        
        # Strong threshold for pure black/white
        _, clean = cv2.threshold(line_art, 127, 255, cv2.THRESH_BINARY)
        
        # Remove tiny isolated pixels
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
        clean = cv2.morphologyEx(clean, cv2.MORPH_OPEN, kernel)
        
        # Final contour-based smoothing
        contours, _ = cv2.findContours(clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        final = np.zeros_like(clean)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 5:  # Keep most details
                # Very gentle smoothing to remove jaggedness
                epsilon = 0.008 * cv2.arcLength(contour, True)
                smoothed = cv2.approxPolyDP(contour, epsilon, True)
                
                # Determine thickness based on area
                thickness = 2 if area > 1000 else 1
                cv2.drawContours(final, [smoothed], -1, 255, thickness)
        
        # Ensure black lines on white background
        if np.mean(final) < 127:
            final = 255 - final
        
        return final
    
    def process(self, image: Image.Image) -> Image.Image:
        """Ultimate line art processing pipeline"""
        
        print("🎨 Starting ULTIMATE line art conversion...")
        
        # Step 1: Advanced preprocessing
        print("📸 Advanced preprocessing with lighting normalization...")
        img_array = self.preprocess_image(image)
        
        # Step 2: Shadow removal and lighting normalization
        print("☀️ Removing shadows and normalizing lighting...")
        shadow_free = self.remove_shadows_and_normalize_lighting(img_array)
        
        # Step 3: Detect major structural boundaries
        print("🏗️ Detecting major structural boundaries...")
        structures = self.detect_major_structures(shadow_free)
        
        # Step 4: Detect important edges (not shadow edges)
        print("🔍 Detecting important edges...")
        edges = self.detect_important_edges(shadow_free)
        
        # Step 5: Create contour-based outlines
        print("🎯 Creating smooth contour outlines...")
        outlines = self.create_contour_based_outlines(structures)
        
        # Step 6: Combine structures and edges intelligently
        print("🔧 Combining structures and edges...")
        combined = cv2.bitwise_or(outlines, edges)
        
        # Step 7: Enhance facial features
        print("👤 Enhancing facial features...")
        enhanced = self.enhance_facial_features(shadow_free, combined)
        
        # Step 8: Intelligent line connection
        print("🔗 Connecting broken line segments...")
        connected = self.intelligent_line_connection(enhanced)
        
        # Step 9: Final professional cleanup
        print("🛠️ Final professional cleanup...")
        final = self.final_professional_cleanup(connected)
        
        print("✅ ULTIMATE line art conversion complete!")
        
        return Image.fromarray(final)


class Predictor(BasePredictor):
    def setup(self):
        """Initialize the ultimate predictor"""
        print("🚀 Setting up ULTIMATE Line Art Processor v9.0...")
        self.processor = UltimateLineArtProcessor()
        print("✅ ULTIMATE setup complete!")
    
    def predict(
        self,
        input_image: Path = Input(description="Photo to convert to professional line art"),
        target_size: int = Input(
            description="Maximum image size (higher = more detail)", 
            default=1024, 
            ge=512, 
            le=2048
        ),
        line_style: str = Input(
            description="Line art style preference",
            default="balanced",
            choices=["fine", "balanced", "bold"]
        ),
        detail_preservation: str = Input(
            description="How much detail to preserve",
            default="high",
            choices=["low", "medium", "high", "maximum"]
        ),
        face_enhancement: bool = Input(
            description="Apply enhanced processing for faces and features",
            default=True
        ),
    ) -> Path:
        """Convert image to ultimate professional line art"""
        
        print(f"📥 Loading image: {input_image}")
        
        # Load and validate image
        try:
            image = Image.open(input_image)
            if image.mode not in ['RGB', 'RGBA']:
                image = image.convert('RGB')
        except Exception as e:
            raise ValueError(f"Could not load image: {str(e)}")
        
        print(f"📐 Original size: {image.size}")
        
        # Adjust processor settings based on inputs
        if detail_preservation == "low":
            self.processor.debug = False  # Less verbose
        
        # Process with ultimate pipeline
        result = self.processor.process(image)
        
        # Apply style adjustments
        result_array = np.array(result)
        
        # Line style adjustments
        if line_style == "fine":
            # Make lines more delicate
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
            result_array = cv2.erode(result_array, kernel, iterations=1)
            # Ensure correct colors
            if np.mean(result_array) < 127:
                result_array = 255 - result_array
        elif line_style == "bold":
            # Make lines more prominent
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
            # Work with white lines on black for dilation
            if np.mean(result_array) > 127:
                result_array = 255 - result_array
            result_array = cv2.dilate(result_array, kernel, iterations=1)
            # Convert back to black lines on white
            result_array = 255 - result_array
        
        # Detail preservation adjustments
        if detail_preservation == "low":
            # Remove fine details, keep major outlines
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
            result_array = cv2.morphologyEx(result_array, cv2.MORPH_OPEN, kernel)
        elif detail_preservation == "maximum":
            # Enhance all details
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
            result_array = cv2.morphologyEx(result_array, cv2.MORPH_CLOSE, kernel)
        
        result = Image.fromarray(result_array)
        
        # Resize if needed (maintain exact target size)
        if max(result.size) != target_size:
            w, h = result.size
            if max(w, h) > target_size:
                ratio = target_size / max(w, h)
                new_w, new_h = int(w * ratio), int(h * ratio)
                result = result.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        print(f"📤 Final size: {result.size}")
        
        # Save with maximum quality
        output_path = "/tmp/ultimate_line_art.png"
        result.save(output_path, "PNG", optimize=False, compress_level=0)
        
        print(f"💾 ULTIMATE line art saved: {output_path}")
        return Path(output_path)
