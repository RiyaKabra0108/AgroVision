import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
import matplotlib.pyplot as plt

# Paths
TRAIN_DIR = 'Dataset/train'
VALID_DIR = 'Dataset/valid'
IMG_SIZE = (224, 224)
BATCH_SIZE = 32

def analyze_dataset(directory, title, filename):
    print(f"Analyzing {title} dataset...")
    classes = sorted(os.listdir(directory))
    counts = []
    for c in classes:
        counts.append(len(os.listdir(os.path.join(directory, c))))
    
    plt.figure(figsize=(12, 6))
    plt.bar(classes, counts, color='skyblue')
    plt.xticks(rotation=90)
    plt.title(f'Class Distribution - {title}')
    plt.xlabel('Classes')
    plt.ylabel('Number of Images')
    plt.tight_layout()
    plt.savefig(filename)
    plt.close()
    
    print(f"Total images in {title}: {sum(counts)}")
    return classes

def extract_features(directory):
    dataset = tf.keras.utils.image_dataset_from_directory(
        directory,
        labels='inferred',
        label_mode='int',
        class_names=None,
        color_mode='rgb',
        batch_size=BATCH_SIZE,
        image_size=IMG_SIZE,
        shuffle=False
    )
    
    class_names = dataset.class_names
    
    # Load MobileNetV2 as feature extractor
    base_model = MobileNetV2(input_shape=(224, 224, 3), include_top=False, weights='imagenet', pooling='avg')
    
    features = []
    labels = []
    
    print(f"Extracting features from {directory}...")
    for images, batch_labels in dataset:
        # Preprocess for MobileNetV2 (scales pixels to [-1, 1])
        preprocessed_images = preprocess_input(images)
        batch_features = base_model.predict(preprocessed_images, verbose=0)
        features.append(batch_features)
        labels.append(batch_labels.numpy())
        
    features = np.vstack(features)
    labels = np.concatenate(labels)
    
    return features, labels, class_names

if __name__ == '__main__':
    # Analysis
    classes = analyze_dataset(TRAIN_DIR, 'Training', 'train_distribution.png')
    analyze_dataset(VALID_DIR, 'Validation', 'valid_distribution.png')
    
    # Save classes list
    with open('classes.txt', 'w') as f:
        for c in classes:
            f.write(c + '\n')
            
    # Feature Extraction
    print("Starting feature extraction. This may take a while depending on your hardware...")
    
    train_features, train_labels, class_names = extract_features(TRAIN_DIR)
    np.save('features_train.npy', train_features)
    np.save('labels_train.npy', train_labels)
    print(f"Saved training features shape: {train_features.shape}")
    
    valid_features, valid_labels, _ = extract_features(VALID_DIR)
    np.save('features_valid.npy', valid_features)
    np.save('labels_valid.npy', valid_labels)
    print(f"Saved validation features shape: {valid_features.shape}")
    
    print("Feature extraction complete!")
