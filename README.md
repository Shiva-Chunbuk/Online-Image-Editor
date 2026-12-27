# Luma · Online Image Editor

[Open the hosted editor](https://online-image-editor-nnwfbgc5hnx3ntmhjmgszh.streamlit.app/)

A Streamlit photo editor with live filter previews, a draggable before/after view and batch export. Open a photo, try a look and use **Compare** to check the result against the original.

![Luma showing an alpine lake before and after a colour adjustment](preview.png)

## Run locally

Use Python 3.11 or 3.12. From the repository folder in PowerShell, run

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m streamlit run streamlit_app.py --server.address 127.0.0.1
```

Smart tools download their model files on first use. To prepare them in advance, run `.\.venv\Scripts\python vision.py`. The files total about 4.5 MiB. The loader checks each file against a SHA-256 digest and keeps it in `.models/`. Once installed, the editor can run offline.

## Try it

1. Choose **Vivid** under the lake photo. Adjust intensity, warmth or contrast and drag the **Compare** divider. Double-click a slider to reset it.
2. Select **Apply edits** to add the change to history. Switching tools or exporting also applies pending colour adjustments. **Undo** and **Redo** step through edits. The top reset button restores the original.
3. Open **Samples → Group portrait → Smart** to try face blur, background removal, subject masks or 2× and 4× upscaling. Undo between experiments. Check the edges of the cutout and every face before sharing.
4. Use **Crop** to move or resize the selection, rotate or flip. **Resize** can keep the aspect ratio. In **Erase**, paint a small object and select **Remove selection**. Inpainting works best on a simple background.
5. **Export** saves the edited image at its working resolution. PNG preserves transparency. WebP supports transparency and adjustable quality. JPEG fills transparent areas with white.

For a batch, select multiple images in **Open image** or drop them onto the editor. Choose a common filter, optional auto enhancement, maximum side length and output format. **Download ZIP** processes the selected originals independently of the current canvas.

## How it works

```mermaid
flowchart LR
    A[Open image] --> B[Validate size and correct EXIF orientation]
    B --> C[Session image]
    C --> D[Preview adjustments]
    D -->|Apply| E[Full-resolution edit]
    C --> F[Crop, resize or smart tool]
    F --> E
    E --> G[Lossless history]
    G -->|Undo or redo| C
    G --> H[PNG, JPEG or WebP]
    I[Multiple files] --> J[Validate and process one at a time]
    J --> K[ZIP download]
```

- `frontend/` handles the canvas, brush, crop coordinates, sliders and downloads. `streamlit_app.py` connects the controls to the current session.
- `editor.py` handles image I/O, transparency, geometry, history and export. The browser receives reduced previews for large photos. Full edits use the session image.
- `filters.py` uses NumPy and OpenCV for colour adjustments, CLAHE on the lightness channel, pencil sketch, face blur and Telea inpainting.
- `vision.py` runs [U²-NetP](https://github.com/xuebinqin/U-2-Net) through ONNX Runtime for foreground segmentation. The same mask supplies the alpha channel for cutouts. [OpenCV SSD](https://github.com/opencv/opencv/tree/4.10.0/samples/dnn/face_detector) finds face boxes and [FSRCNN](https://github.com/Saafke/FSRCNN_Tensorflow) upscales overlapping tiles on the CPU.

## Limits and privacy

- Still JPEG, PNG or WebP files up to 15 MiB each. Every working image, including an enlarged result, must fit within 16 megapixels and 16,383 pixels per side.
- A batch accepts 10 files and 30 MiB of input. The ZIP limit is 60 MiB.
- The original and recent edits live in session memory. Opening another photo or reloading the page starts a new session for editing. Export changes you want to keep.
- Image processing runs on the machine hosting Streamlit. In a local run the photos stay on your computer. On a hosted instance the browser sends them to that server. The editor does not save uploads to disk or send them to a third-party inference service.

## Tests

```powershell
.\.venv\Scripts\python -m unittest discover -s tests
```

The model integration tests run when the files are present in `.models/`.

The lake sample is [Boathouse on a mountain lake by Luca Bravo](https://unsplash.com/photos/brown-house-near-body-of-water-zAjdgNXsMeg), used under the [Unsplash License](https://unsplash.com/license). The U²-NetP ONNX file comes from [rembg](https://github.com/danielgatis/rembg/releases/tag/v0.0.0).
