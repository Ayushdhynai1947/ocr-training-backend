"""
File management service
"""
import os
from datetime import datetime
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class FileService:
    """Service for file operations"""
    
    def __init__(self, config):
        self.config = config
        self.upload_folder = config['UPLOAD_FOLDER']
    
    def generate_unique_filename(self):
        """Generate unique filename based on timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        counter = 1
        
        existing_files = os.listdir(self.upload_folder) if os.path.exists(self.upload_folder) else []
        
        while True:
            base_name = f"img_{timestamp}_{counter:03d}"
            if not any(f.startswith(base_name) for f in existing_files):
                return base_name
            counter += 1
    
    def save_temp_file(self, file, base_filename):
        """Save temporary file"""
        temp_path = os.path.join(self.upload_folder, f"temp_{base_filename}.tmp")
        file.save(temp_path)
        return temp_path
    
    def get_processed_image_path(self, base_filename):
        """Get path for processed image"""
        return os.path.join(self.upload_folder, f"{base_filename}.png")
    
    def save_ground_truth(self, gt_file, base_filename):
        """Save ground truth text file"""
        gt_content = gt_file.read().decode('utf-8').strip()
        
        if gt_content:
            gt_path = os.path.join(self.upload_folder, f"{base_filename}.gt.txt")
            with open(gt_path, 'w', encoding='utf-8') as f:
                f.write(gt_content)
            logger.info(f"Saved ground truth: {gt_path}")
        
        return gt_content
    
    def remove_file(self, file_path):
        """Remove file if it exists"""
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Removed file: {file_path}")
    
    def get_file_counts(self):
        """Get counts of training files"""
        if not os.path.exists(self.upload_folder):
            return {
                'total_images': 0,
                'total_ground_truth_files': 0,
                'matched_pairs': 0
            }
        
        files = os.listdir(self.upload_folder)
        png_files = [f for f in files if f.endswith('.png')]
        gt_files = [f for f in files if f.endswith('.gt.txt')]
        
        return {
            'total_images': len(png_files),
            'total_ground_truth_files': len(gt_files),
            'matched_pairs': min(len(png_files), len(gt_files))
        }
    
    def list_training_pairs(self):
        """List all training data pairs"""
        if not os.path.exists(self.upload_folder):
            return []
        
        files = os.listdir(self.upload_folder)
        png_files = {f.replace('.png', '') for f in files if f.endswith('.png')}
        gt_files = {f.replace('.gt.txt', '') for f in files if f.endswith('.gt.txt')}
        
        # Find matching pairs
        matching_bases = png_files & gt_files
        
        pairs = []
        for base in sorted(matching_bases):
            pairs.append({
                'base_name': base,
                'image_file': f'{base}.png',
                'ground_truth_file': f'{base}.gt.txt'
            })
        
        return pairs