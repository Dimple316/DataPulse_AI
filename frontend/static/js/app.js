
document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("uploadForm");

    if (!form) return;

    const fileInput = document.getElementById("dataset");
    const dropZone = document.getElementById("dropZone");
    const selectedFile = document.getElementById("selectedFile");
    const fileName = document.getElementById("fileName");
    const fileSize = document.getElementById("fileSize");
    const removeFile = document.getElementById("removeFile");
    const uploadButton = document.getElementById("uploadButton");
    const buttonText = document.getElementById("buttonText");
    const statusMessage = document.getElementById("statusMessage");
    const progressTrack = document.getElementById("progressTrack");

    const MAX_SIZE = 50 * 1024 * 1024;
    const ALLOWED = ["csv", "xlsx", "xls"];

    let currentFile = null;

    function validateFile(file) {
        if (!file) return "Please select a dataset.";

        const extension = file.name.split(".").pop().toLowerCase();

        if (!ALLOWED.includes(extension)) {
            return "Please choose a CSV, XLSX or XLS file.";
        }

        if (file.size === 0) {
            return "The selected file is empty.";
        }

        if (file.size > MAX_SIZE) {
            return "File size exceeds the 50 MB limit.";
        }

        return null;
    }

    function showStatus(message, type = "") {
        statusMessage.textContent = message;
        statusMessage.className = "upload-status";

        if (type) statusMessage.classList.add(type);
    }

    function selectFile(file) {
        const error = validateFile(file);

        if (error) {
            currentFile = null;
            fileInput.value = "";
            selectedFile.hidden = true;
            showStatus(error, "error");
            return;
        }

        currentFile = file;
        fileName.textContent = file.name;

        fileSize.textContent =
            file.size < 1024 * 1024
                ? `${(file.size / 1024).toFixed(1)} KB`
                : `${(file.size / (1024 * 1024)).toFixed(2)} MB`;

        selectedFile.hidden = false;
        showStatus("");
    }

    function clearFile() {
        currentFile = null;
        fileInput.value = "";
        selectedFile.hidden = true;
        showStatus("");
    }

    fileInput.addEventListener("change", () => {
        if (fileInput.files.length) {
            selectFile(fileInput.files[0]);
        }
    });

    removeFile.addEventListener("click", clearFile);

    ["dragenter", "dragover"].forEach(name => {
        dropZone.addEventListener(name, event => {
            event.preventDefault();
            dropZone.classList.add("drag-over");
        });
    });

    ["dragleave", "drop"].forEach(name => {
        dropZone.addEventListener(name, event => {
            event.preventDefault();
            dropZone.classList.remove("drag-over");
        });
    });

    dropZone.addEventListener("drop", event => {
        const file = event.dataTransfer.files[0];

        if (!file) return;

        selectFile(file);

        if (validateFile(file)) return;

        const transfer = new DataTransfer();
        transfer.items.add(file);
        fileInput.files = transfer.files;
    });

    form.addEventListener("submit", async event => {
        event.preventDefault();

        const file = currentFile || fileInput.files[0];
        const error = validateFile(file);

        if (error) {
            showStatus(error, "error");
            return;
        }

        const formData = new FormData();
        formData.append("dataset", file);

        uploadButton.disabled = true;
        buttonText.textContent = "Analyzing dataset...";
        progressTrack.hidden = false;

        showStatus("Uploading and analyzing your dataset...");

        try {
            const response = await fetch("/api/upload", {
                method: "POST",
                body: formData
            });

            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(
                    result.message || "Dataset upload failed."
                );
            }

            if (!result.dataset_url) {
                throw new Error("The server did not return a dataset page.");
            }

            showStatus("Dataset uploaded successfully. Opening workspace...", "success");

            window.location.assign(result.dataset_url);

        } catch (error) {
            console.error(error);
            showStatus(error.message || "An unexpected error occurred.", "error");

            uploadButton.disabled = false;
            buttonText.textContent = "Upload & Analyze";
            progressTrack.hidden = true;
        }
    });
});
