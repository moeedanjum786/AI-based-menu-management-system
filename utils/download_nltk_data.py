"""
Download required NLTK data
"""

import nltk
import os

def download_nltk_data():
    """Download required NLTK packages"""
    
    print("\n" + "="*60)
    print("📥 DOWNLOADING NLTK DATA")
    print("="*60 + "\n")
    
    # Create nltk_data directory in project
    nltk_data_dir = os.path.join(os.getcwd(), 'nltk_data')
    if not os.path.exists(nltk_data_dir):
        os.makedirs(nltk_data_dir)
    
    # Add to NLTK data path
    nltk.data.path.append(nltk_data_dir)
    
    packages = [
        'punkt',
        'stopwords',
        'wordnet',
        'averaged_perceptron_tagger',
        'vader_lexicon'
    ]
    
    for package in packages:
        print(f"Downloading {package}...")
        try:
            nltk.download(package, download_dir=nltk_data_dir, quiet=True)
            print(f"✅ {package}")
        except Exception as e:
            print(f"❌ {package}: {e}")
    
    print("\n" + "="*60)
    print("✅ NLTK DATA DOWNLOADED!")
    print("="*60 + "\n")

if __name__ == "__main__":
    download_nltk_data()