# KidneyCyst

[![Latest release](https://img.shields.io/github/v/release/juglab/KidneyCyst?label=release)](https://github.com/juglab/KidneyCyst/releases/latest)
[![Checks](https://github.com/juglab/KidneyCyst/actions/workflows/ci.yml/badge.svg)](https://github.com/juglab/KidneyCyst/actions/workflows/ci.yml)
[![License: BSD-3-Clause](https://img.shields.io/badge/license-BSD--3--Clause-blue.svg)](LICENSE)
![Platforms](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey)

**Automatic outlines and area measurement of the zebrafish pronephros (larval kidney) in GFP images, with a review screen for checking every result.**

KidneyCyst is a desktop app for biologists. Choose a folder of TIFF images (one plate). A deep-learning model
([nnU-Net](https://github.com/MIC-DKFZ/nnUNet)) outlines the kidney in each image. You then check each outline and
correct it if needed, and export an Excel table and a report. You don't need to program, and your images stay on
your computer.

<p align="center"><img src="docs/images/review.png" width="820" alt="KidneyCyst review screen: a zebrafish pronephros outlined by the model, with the area and keyboard-driven review buttons"></p>

## Download

**Current version: 0.3.1** (model KC016). [Release notes](https://github.com/juglab/KidneyCyst/releases/tag/v0.3.1) · [All releases](https://github.com/juglab/KidneyCyst/releases)

| Your computer | Download | Size |
|---|---|---|
| **Mac** (Apple Silicon: M1 or later) | [KidneyCyst-Mac.zip](https://github.com/juglab/KidneyCyst/releases/download/v0.3.1/KidneyCyst-Mac.zip) | 243 MB |
| **Windows** (64-bit) | [KidneyCyst-Windows.zip](https://github.com/juglab/KidneyCyst/releases/download/v0.3.1/KidneyCyst-Windows.zip) | 245 MB |
| **Linux** (x86-64) | [KidneyCyst-Linux.zip](https://github.com/juglab/KidneyCyst/releases/download/v0.3.1/KidneyCyst-Linux.zip) | 245 MB |

Checksums: [SHA256SUMS.txt](https://github.com/juglab/KidneyCyst/releases/download/v0.3.1/SHA256SUMS.txt). You download it **once**: the app keeps itself (and its model) up to date.

## Install (once, about 10 minutes)

1. Unzip the download, for example into **Documents**.
2. Double-click **Install KidneyCyst** in the unzipped folder.
   - **Mac:** the first time, right-click it, choose **Open**, then **Open** again (the app is not yet signed by Apple).
   - **Windows:** if you see *"Windows protected your PC"*, click **More info**, then **Run anyway**.
3. Wait for the green box **Sample-image test passed**. The installer needs internet: it downloads Python and PyTorch.

You get a **KidneyCyst** app with its own icon. On a Mac it is in Applications and on the Desktop. On Windows it is on
the desktop and in the Start menu. A graphics card is used automatically if there is one (NVIDIA, or the Apple GPU).
Without one it still works, just more slowly (about a minute per image).

## Use it

| Step | What you do |
|---|---|
| **1. New analysis** | On the start page, click **Choose image folder…** and pick a folder of TIFFs (GFP in the first channel). |
| **2. Detect** | Click **Run detection**. With a graphics card it takes seconds per image. |
| **3. Review** | Check each outline. **A** accepts it, **N** means no kidney, and you can paint or erase to fix one. Images that need a look come first. |
| **4. Results** | Use **Open report** for an overview page with thumbnails, or **Open Excel table** for areas, your decisions and the settings used. |

<p align="center">
<img src="docs/images/start-page.png" width="49%" alt="Start page with New analysis and the list of runs">
<img src="docs/images/run-page.png" width="49%" alt="Run page with the three steps: detect, review, results">
</p>

Your images are never changed. Results go into a new folder next to them, `<your folder>_kidneycyst`.
For the full guide, see the [User guide](docs/USER_GUIDE.md), which is also in the app under **Help**.

**Optional:**
- Run detection on a more powerful computer or a Slurm cluster over SSH. The app can install itself there.
- Use the outlines in [QuPath](https://qupath.github.io/).

## Updates

The app checks GitHub for a new version once a day, downloads it in the background and installs it at the next start.
New models arrive the same way: you can keep working while one downloads, and it is used from the next start (or click **Use it now**).
You can turn automatic updates off in **Help → About**. What changed in each version: [CHANGELOG.md](CHANGELOG.md).

## Model and validation

| | |
|---|---|
| Model | **KC016**: nnU-Net v2, 2-D, 512 × 512 px patches, trained on **1,013** hand-outlined images from 5 imaging sessions (2 and 3 dpf). |
| Accuracy (leave-one-session-out) | Area within **10%** of the manual outline for **90.1%** of images (within 20%: 97.6%). Median Dice **0.943**. |
| Weights | [model-KC016 release](https://github.com/juglab/KidneyCyst/releases/tag/model-KC016). The app downloads it by itself. |
| Details | [Model card](docs/release/MODEL_CARD.md): per-session results, training data, earlier models |

**Known limitations**
- **Faint kidneys are harder.** Only 68.8% of faint kidneys (n = 64) are within 10%, which is why the app flags them as *check first*.
- **Validated on wild-type larvae only.** The model was trained on wild-type Tg(wt1b:GFP) larvae with drug-induced cysts, at 2–3 dpf. It has not yet been validated on genetic mutants or other stages. Review the outlines whenever your images differ.
- **It measures the area of the whole kidney, not each cyst.** The *grade* and *elbow length* shown in the review screen are **beta** and not yet validated against manual grading.

## Privacy and network use

- The app runs a local web page on your own computer (`127.0.0.1`). **Images and results are never uploaded.**
- Internet use is limited to:
  - the installer;
  - the daily update check and update downloads from GitHub (can be turned off);
  - things you ask for: the QuPath download, or a remote computer you set up.

## How to cite

If you use KidneyCyst in your work, please cite it (GitHub's **"Cite this repository"** button uses [CITATION.cff](CITATION.cff)).
Please also cite nnU-Net.

> Kukde A. D., Toločkovs N., Rocha G., Benmerah A., Jug F. *KidneyCyst: automated segmentation and area measurement of the zebrafish pronephros* (version 0.3.1). 2026. https://github.com/juglab/KidneyCyst

```bibtex
@software{kidneycyst,
  author  = {Kukde, Aman Dhanraj and Toločkovs, Nikita and Rocha, Guillaume and Benmerah, Alexandre and Jug, Florian},
  title   = {{KidneyCyst}: automated segmentation and area measurement of the zebrafish pronephros},
  version = {0.3.1},
  year    = {2026},
  url     = {https://github.com/juglab/KidneyCyst}
}

@article{isensee2021nnunet,
  author  = {Isensee, Fabian and Jaeger, Paul F. and Kohl, Simon A. A. and Petersen, Jens and Maier-Hein, Klaus H.},
  title   = {{nnU-Net}: a self-configuring method for deep learning-based biomedical image segmentation},
  journal = {Nature Methods}, volume = {18}, pages = {203--211}, year = {2021},
  doi     = {10.1038/s41592-020-01008-z}
}
```

## Authors and acknowledgements

- **Aman Dhanraj Kukde** and **Florian Jug**: Multimodal AI Across Scales (MAiAS), Computational Biology Research Centre, Human Technopole, Milan, Italy.
- **Nikita Toločkovs**, **Guillaume Rocha** and **Alexandre Benmerah**: Laboratory of Hereditary Kidney Diseases, Institut Imagine, INSERM UMR 1163, Université Paris Cité, Paris, France.

The images and the manual outlines used for training are from Institut Imagine.

## Support

- To report a problem, use [GitHub Issues](https://github.com/juglab/KidneyCyst/issues), or **Help → Report a problem** in the app, which copies the diagnostics for you.
- Contact: aman.kukde@fht.org

## For developers

```bash
pip install -e ".[predict]"
kidneycyst --help            # command line: kidneycyst run <folder> --out <results folder>
python -m kidneycyst.webapp  # the app
```

| | |
|---|---|
| Install zips | `python installer/build_dist.py <dest> --zip` (needs the trained model folder) |
| Releases | [docs/RELEASING.md](docs/RELEASING.md): set `__version__`, add a CHANGELOG section, push a `vX.Y.Z` tag |
| Checks | `scripts/ci_checks.py` (runs on GitHub for every push); `scripts/ui_flow_test.py <work dir>` (Playwright) |

## License

The source code is released under the [BSD 3-Clause License](LICENSE). The trained model weights and the sample image
are not covered by it: they are shared with the releases for research use, and their reuse terms are still being agreed
with Institut Imagine, so please contact us before redistributing them. The installer also downloads third-party packages under their own
licenses, which are listed in `THIRD_PARTY_NOTICES.txt` in the install folder and under **Help → Licenses**.
