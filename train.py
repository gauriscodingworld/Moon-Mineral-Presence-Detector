import numpy as np
import tensorflow as tf
import glob

PATCH_DIR = "data/patches"

def load_data():
    X, y_feo, y_tio2 = [], [], []

    img_files = sorted(glob.glob(f"{PATCH_DIR}/img_*.npy"))
    
    if len(img_files) == 0:
        raise ValueError(f"No patch files found in {PATCH_DIR}")

    for f in img_files:
        idx = f.split("_")[-1].split(".")[0]

        img = np.load(f)
        feo = np.load(f"{PATCH_DIR}/feo_{idx}.npy")
        tio2 = np.load(f"{PATCH_DIR}/tio2_{idx}.npy")

        X.append(img)
        # Handle scalar values from np.load
        y_feo.append(float(feo) if np.isscalar(feo) else float(feo.item()))
        y_tio2.append(float(tio2) if np.isscalar(tio2) else float(tio2.item()))

    X = np.array(X).astype("float32")
    
    # Normalize safely
    x_max = X.max()
    if x_max > 0:
        X = X / x_max
    else:
        print("Warning: All values in X are zero, skipping normalization")
    
    X = np.expand_dims(X, axis=-1)

    y_feo = np.array(y_feo).astype("float32")
    y_tio2 = np.array(y_tio2).astype("float32")

    return X, y_feo, y_tio2

def build_model():
    inp = tf.keras.layers.Input(shape=(256,256,1))

    x = tf.keras.layers.Conv2D(16, 3, activation="relu")(inp)
    x = tf.keras.layers.MaxPooling2D()(x)

    x = tf.keras.layers.Conv2D(32, 3, activation="relu")(x)
    x = tf.keras.layers.MaxPooling2D()(x)

    x = tf.keras.layers.Conv2D(64, 3, activation="relu")(x)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)

    feo_out = tf.keras.layers.Dense(1, name="feo")(x)
    tio2_out = tf.keras.layers.Dense(1, name="tio2")(x)

    model = tf.keras.models.Model(inputs=inp, outputs=[feo_out, tio2_out])
    model.compile(
        optimizer="adam",
        loss={"feo": "mse", "tio2": "mse"},
        metrics={"feo": "mae", "tio2": "mae"}
    )
    return model

if __name__ == "__main__":
    print("Loading data...")
    X, y_feo, y_tio2 = load_data()
    print(f"Loaded {len(X)} patches")
    print(f"X shape: {X.shape}, y_feo shape: {y_feo.shape}, y_tio2 shape: {y_tio2.shape}")
    
    print("Building model...")
    model = build_model()
    model.summary()

    print("Training model...")
    model.fit(
        X, {"feo": y_feo, "tio2": y_tio2},
        epochs=20,
        batch_size=16,
        validation_split=0.2,
        verbose=1
    )

    model.save("moon_mineral_model.h5")
    print("Model saved!")
