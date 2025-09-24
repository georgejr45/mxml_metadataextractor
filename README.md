# mzML Metadata Extractor

> Large-file-safe, iterative mzML metadata extractor

`mzml_metadata_extraction.py` is a **memory-efficient** command-line tool that extracts **header-level metadata** (with optional spectra & chromatogram summaries) from any mzML file (Proteomics Standards Initiative format) and dumps it as **JSON** or **JSON Lines**.

---

## ✨ What it does

- Only **header-level** elements are parsed by default.
- Spectra and chromatograms are **streamed**, so scripts works on large files


| Section | Always included? | Description |
|---|---|---|
| `cvList` | ✅ | Controlled vocabularies used |
| `fileDescription` | ✅ | File content, source files, contact |
| `sampleList` | ✅ | Sample metadata |
| `instrumentConfigurationList` | ✅ | Instrument configurations |
| `softwareList` | ✅ | Acquisition & processing software |
| `dataProcessingList` | ✅ | Processing methods |
| `acquisitionSettingsList` | ✅ | Acquisition settings |
| `run` | optional (`--spectra`) | Run-level attributes |
| `spectrumList` | optional (`--spectra`) | One dict per spectrum (id, index, MS level, etc.) |
| `chromatogramList` | optional (`--chromatograms`) | One dict per chromatogram (id, index, etc.) |

---

## 🚀 Quick start

```bash
# Install the libraries
pip install -r requirements.txt

## Header only (fastest)
python mzml_metadata_extraction.py sample.mzML

# + spectra (run + spectrumList)
python mzml_metadata_extraction.py sample.mzML --spectra

# + chromatograms
python mzml_metadata_extraction.py sample.mzML --chromatograms

# Everything
python mzml_metadata_extraction.py sample.mzML --spectra --chromatograms

---
```

## 📖 CLI reference

```bash
$ python mzml_metadata_extraction.py --help
Usage: mzml_metadata_extraction.py [-h] [--spectra] [--chromatograms] mzml_file

Arguments:
  mzml_file

options:
  -h, --help       show this help message and exit
  --spectra        include spectra
  --chromatograms  include chromatograms


  ---
  ```

## 🧪 Output schema (JSON)
The emitted JSON template:

```bash

{
  "mzML": {
    "cvList": {},
    "fileDescription": {},
    "referenceableParamGroupList": {},
    "sampleList": {},
    "softwareList": {},
    "acquisitionSettingsList": {},
    "instrumentConfigurationList": {},
    "dataProcessingList": {},
    "run": {
      "spectrumList": {},
      "chromatogramList": {}
    }
  }
}



```

# mzML-mcp-server

A lightweight **FastMCP server** that exposes an **SSE transport** endpoint for extracting **header-level metadata (options spectrumList and chromatogramList)** from mzML mass-spectrometry files.

---

## 🔧 What it does

- Exposes MCP tool: `extract_metadata`, `extract_with spectra`, `extract_full_metadata`
- Accepts any mzML file path (local or remote mount).
- Uses **SSE (Server-Sent Events)** over HTTP 1.1 so any MCP client can connect.

---

## ⚡ Quick start

1. **Install**
   ```bash
   pip install --no-cache-dir fastmcp lxml  rich
   # or go inside the folder `mcp_sse` and `pip install -r requirements.txt`
   ```

2. Run the server
    ```bash
    python mcp_see_metadata_extract.py
    ```

3. Connect from a client
    ```bash
    {"mcpServers": {
    "mzml-meta": {
      "url": "http://localhost:8000/sse"
    }}
    }
    ```

## Acknowledgement:
Funded by the Deutsche Forschungsgesellschaft (DFG, German Research Foundation) under the National Research Data Infrastructure – NFDI/1 – Project number 441958208