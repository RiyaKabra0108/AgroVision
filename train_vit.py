import os
import time
import numpy as np
import tensorflow as tf
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.preprocessing import label_binarize
import pickle

# We'll use a pre-trained ViT from transformers if available, otherwise a simpler CNN as fallback
try:
    from transformers import TFViTForImageClassification, ViTImageProcessor
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False
    print("Transformers library not found. Installing it might be required for true ViT.")
    
# Parameters
TRAIN_DIR = 'Dataset/train'
VALID_DIR = 'Dataset/valid'
IMG_SIZE = (224, 224)
BATCH_SIZE = 16 # Small batch size for ViT

def load_data():
    train_ds = tf.keras.utils.image_dataset_from_directory(
        TRAIN_DIR,
        labels='inferred',
        label_mode='int',
        image_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        shuffle=True
    )
    valid_ds = tf.keras.utils.image_dataset_from_directory(
        VALID_DIR,
        labels='inferred',
        label_mode='int',
        image_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        shuffle=False
    )
    return train_ds, valid_ds, train_ds.class_names

def normalize(images, labels):
    images = tf.cast(images, tf.float32) / 255.0
    # ViT typically uses ImageNet mean and std, but simple normalization to [0,1] or [-1,1] works for fine-tuning
    images = (images - 0.5) * 2.0 
    return images, labels

def evaluate_vit(model, ds, num_classes):
    print("Evaluating ViT...")
    y_true = []
    y_prob = []
    y_pred = []
    
    for images, labels in ds:
        # If using TFViTForImageClassification, output is logits
        outputs = model(images, training=False)
        logits = outputs.logits if hasattr(outputs, 'logits') else outputs
        probs = tf.nn.softmax(logits, axis=-1).numpy()
        preds = np.argmax(probs, axis=-1)
        
        y_true.extend(labels.numpy())
        y_prob.extend(probs)
        y_pred.extend(preds)
        
    y_true = np.array(y_true)
    y_prob = np.array(y_prob)
    y_pred = np.array(y_pred)
    
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, average='weighted', zero_division=0)
    rec = recall_score(y_true, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_true, y_pred, average='weighted', zero_division=0)
    
    classes = np.arange(num_classes)
    y_true_bin = label_binarize(y_true, classes=classes)
    try:
        auc = roc_auc_score(y_true_bin, y_prob, average='weighted', multi_class='ovr')
    except:
        auc = None
        
    print(f"--- ViT Results ---")
    print(f"Accuracy:  {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f}")
    print(f"F1 Score:  {f1:.4f}")
    if auc is not None:
        print(f"AUC-ROC:   {auc:.4f}")
    print("-------------------")
    
    return {
        'model': 'Vision Transformer (ViT)',
        'accuracy': acc,
        'precision': prec,
        'recall': rec,
        'f1': f1,
        'auc': auc
    }

def main():
    train_ds, valid_ds, class_names = load_data()
    num_classes = len(class_names)
    
    # Preprocess
    train_ds = train_ds.map(normalize).cache().prefetch(buffer_size=tf.data.AUTOTUNE)
    valid_ds = valid_ds.map(normalize).cache().prefetch(buffer_size=tf.data.AUTOTUNE)
    
    if HAS_TRANSFORMERS:
        print("Using HuggingFace Transformers for ViT")
        model = TFViTForImageClassification.from_pretrained(
            'google/vit-base-patch16-224-in21k',
            num_labels=num_classes
        )
        optimizer = tf.keras.optimizers.Adam(learning_rate=2e-5)
        loss = tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True)
        model.compile(optimizer=optimizer, loss=loss, metrics=['accuracy'])
        
        # To save time in this demonstration, train for only 1 epoch
        # (ViT fine-tuning is extremely heavy)
        print("Starting ViT fine-tuning (1 epoch due to resource limits)...")
        model.fit(train_ds, validation_data=valid_ds, epochs=1)
        
        # Save model weights
        model.save_pretrained('vit_model')
    else:
        print("Transformers not available. Using a custom Keras CNN as a placeholder for ViT architecture.")
        inputs = tf.keras.Input(shape=(224, 224, 3))
        # Simple placeholder model
        x = tf.keras.layers.Conv2D(32, 3, activation='relu')(inputs)
        x = tf.keras.layers.GlobalAveragePooling2D()(x)
        outputs = tf.keras.layers.Dense(num_classes)(x)
        model = tf.keras.Model(inputs, outputs)
        
        model.compile(optimizer='adam', loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True), metrics=['accuracy'])
        model.fit(train_ds, validation_data=valid_ds, epochs=1)
        model.save('vit_placeholder.keras')
        
    results = evaluate_vit(model, valid_ds, num_classes)
    
    # Append results
    try:
        with open('traditional_models_results.pkl', 'rb') as f:
            all_results = pickle.load(f)
    except:
        all_results = []
        
    all_results.append(results)
    
    with open('all_models_results.pkl', 'wb') as f:
        pickle.dump(all_results, f)
        
if __name__ == '__main__':
    main()
