# Retinal Vessel Segmentation

This project extracts blood vessels from color fundus photographs using pixel-level semantic segmentation. It trains and evaluates three U-Net variants in PyTorch and serves the selected checkpoints through a Flask API. The Vue interface lets users choose a model, upload one or more images, compare segmentation overlays with the original images, and download the results.

## From Data to Results

~~~mermaid
flowchart LR
    A["DRIVE fundus images and manual masks"] --> B["Pairing, splitting, and augmentation"]
    B --> C["PyTorch training and validation"]
    C --> D["Single-channel model checkpoints"]
    D --> E["Held-out test evaluation"]
    D --> F["Flask model inference"]
    G["Vue image upload and model selection"] --> F
    F --> H["Probability maps, binary masks, and image metrics"]
    H --> I["Interactive previews, downloads, and SQLite history"]
~~~

### 1. Data Preparation and Training

Each DRIVE fundus image is paired with its manual vessel mask. A fixed 20% of the official training split is reserved for validation. The remaining training pairs are augmented with horizontal flips, vertical flips, and rotations applied to both the image and its mask. The official test split is held out for offline evaluation. Images and masks are resized to 512 × 512 pixels, with nearest-neighbor interpolation preserving discrete mask labels.

All three architectures share the same preprocessing, training objective, and checkpoint format so they can be compared under the same protocol.

| Model | Architecture |
| --- | --- |
| U-Net | The encoder extracts features at multiple scales. The decoder upsamples and concatenates skip features at each matching resolution. |
| Attention U-Net | Attention gates use decoder features to spatially weight the encoder features passed through skip connections. |
| ResUNet | Residual convolutional blocks are used in the encoder and decoder, alongside the U-Net skip connections. |

Each model predicts one logit per pixel. Training uses Adam and combines **binary cross-entropy with logits and Dice loss**. Cross-entropy supervises individual pixels, while Dice measures overlap with the annotated vessel region. This matters because vessel pixels occupy much less of the image than the background.

Training saves the checkpoint with the lowest validation loss. Offline evaluation loads that checkpoint through the same model configuration and reports IoU (Jaccard), F1, recall, precision, and pixel accuracy on the held-out test split. It also exports side-by-side views of the input image, manual mask, and prediction.

### 2. Inference and Post-processing

The frontend submits the selected model and input images to Flask. The service follows the training pipeline's resizing and normalization conventions and converts each image to a `1 × 3 × 512 × 512` tensor. The model runs in evaluation mode. A sigmoid converts logits to vessel probabilities, which are thresholded at 0.5. The resulting binary mask is resized to the original image dimensions with nearest-neighbor interpolation.

The same mask drives the vessel-only view, overlay, and three-panel comparison. It also provides the foreground pixel percentage, a box-counting estimate of fractal dimension, and a vessel width estimate in pixels based on a distance transform. Supervised metrics such as IoU and F1 are computed separately during offline evaluation using manual masks.

### 3. Web Interface and History

Vue 3, Element Plus, and Axios support single and batch uploads, model selection, slider-based image comparison, and result downloads. Flask exposes inference and history endpoints, JWT authenticates users, and SQLite stores result paths and calculated metrics by user. The [model registry](model_registry.py) keeps the architecture and checkpoint paths consistent across training, evaluation, and serving.

## MAPLES-DR Five-Class Experiment

A separate experiment segments retinal structures and lesions. The preparation script pairs Messidor fundus photographs with MAPLES-DR annotations and combines the masks into five classes covering **background, vessels, optic disc, macula, and lesions**. A five-channel U-Net uses weighted cross-entropy for pixel-level supervision and weighted Tversky loss for region overlap with asymmetric penalties for false positives and false negatives. The experiment has its own training script and checkpoint. The Web inference path uses the single-channel vessel models described above.

### Segmentation Results

![Outputs from U-Net, Attention U-Net, and ResUNet for the same fundus photograph, showing the input, vessels, suspected lesions, optic disc, and macular center](docs/segmentation-comparison.png)

The rows show U-Net, Attention U-Net, and ResUNet on the same input. Green marks vessels, yellow marks suspected lesions, red marks the optic disc, and blue marks the macular center. The comparison makes it easier to inspect thin-vessel connectivity and the predicted locations and boundaries of retinal structures.

## Run Locally

Use Python 3.12 and Node.js. Start the backend from the repository root.

~~~bash
python -m pip install -r requirements_backend.txt
python app.py
~~~

Start the Vue frontend in a separate terminal.

~~~bash
cd frontend
npm install
npm run serve
~~~

Open [http://localhost:8080](http://localhost:8080) and register a local account. The backend listens on `127.0.0.1:5000`. Set `JWT_SECRET_KEY` to keep the signing key stable across restarts, or set `RETINA_ADMIN_PASSWORD` before the first start to initialize an administrator account.

Inference requires a single-channel PyTorch `state_dict` at the path for the selected model. Train the model or obtain compatible weights from a trusted source. The API reports models with missing checkpoints as unavailable.

| Model option | Checkpoint path |
| --- | --- |
| `unet` | `files/checkpoint.pth` |
| `attention_unet` | `files/attention_unet.pth` |
| `resunet` | `files/resunet.pth` |

### Reproduce the DRIVE Pipeline

Download [DRIVE](https://drive.grand-challenge.org/) and put `training/` and `test/` under `DRIVE/` in the repository root. Each split should contain `images/` and `1st_manual/`.

~~~bash
python dataset.py
python train_models.py --model unet
python test.py --model unet
~~~

Use `attention_unet` or `resunet` in place of `unet` to train and evaluate the other models. Evaluation images are written to `results/evaluation/<model>/`.

For the five-class experiment, put the Messidor images in `data/messidor/` and the MAPLES-DR annotations in `data/MAPLES-DR/train/`. Run `python prepare_maples_data.py` followed by `python train_multi_stable.py`.

## Code Guide

| Stage | Entry points |
| --- | --- |
| DRIVE pairing, augmentation, and tensor loading | [dataset.py](dataset.py) · [preprocess.py](preprocess.py) |
| Model architectures and loss functions | [U-Net](model.py) · [Attention U-Net](model_attention_unet.py) · [ResUNet](model_resunet.py) · [loss.py](loss.py) |
| Training, validation, and offline evaluation | [train_models.py](train_models.py) · [test.py](test.py) |
| Five-class data preparation and training | [prepare_maples_data.py](prepare_maples_data.py) · [dataset_multi.py](dataset_multi.py) · [train_multi_stable.py](train_multi_stable.py) |
| Inference service and web interface | [app.py](app.py) · [frontend/](frontend/) |

This project is for teaching and research demonstrations. The code is released under the [MIT License](LICENSE). Each dataset is subject to its own terms of use.
