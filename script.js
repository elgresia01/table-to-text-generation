let selectedFiles = [];

// File upload handling
const fileUpload = document.getElementById('fileUpload');
const fileInput = document.getElementById('dataFiles');
const fileInfo = document.getElementById('fileInfo');
const generateBtn = document.getElementById('generateBtn');
const resultsSection = document.getElementById('resultsSection');
const loadingIndicator = document.getElementById('loadingIndicator');
const resultContent = document.getElementById('resultContent');

fileUpload.addEventListener('click', () => fileInput.click());

fileUpload.addEventListener('dragover', (e) => {
    e.preventDefault();
    fileUpload.classList.add('dragover');
});

fileUpload.addEventListener('dragleave', () => {
    fileUpload.classList.remove('dragover');
});

fileUpload.addEventListener('drop', (e) => {
    e.preventDefault();
    fileUpload.classList.remove('dragover');
    handleFiles(e.dataTransfer.files);
});

fileInput.addEventListener('change', (e) => {
    handleFiles(e.target.files);
});

function handleFiles(files) {
    console.log("handleFiles files:", files); // Debugging
    if (files.length > 1) {
        alert('Hanya boleh mengunggah 1 file.');
        return;
    }

    const allowedTypes = ['text/csv', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'];
    const maxFileSize = 10 * 1024 * 1024; // 10 MB
    const file = files[0];

    if (!allowedTypes.includes(file.type)) {
        alert('Format file tidak didukung. Harap upload file CSV atau XLSX.');
        return;
    }

    if (file.size > maxFileSize) {
        alert(`Ukuran file melebihi 10MB. Harap pilih file lebih kecil.`);
        return;
    }

    selectedFiles = Array.from(files);
    updateFileInfo();
    displayTablePreview(file);
}

function updateFileInfo() {
    if (selectedFiles.length === 0) {
        fileInfo.style.display = 'none';
        return;
    }
    
    fileInfo.style.display = 'block';
    fileInfo.innerHTML = selectedFiles.map(file => 
        `<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
            <span>📄 ${file.name} (${(file.size / 1024 / 1024).toFixed(2)} MB)</span>
            <button type="button" onclick="removeFile('${file.name}')" style="background: #ef4444; color: white; border: none; padding: 0.25rem 0.5rem; border-radius: 4px; cursor: pointer;">✕</button>
        </div>`
    ).join('');
}

function displayTablePreview(file) {
    const tablePreview = document.getElementById("tablePreview");
    tablePreview.innerHTML = "<p>Memuat preview tabel...</p>";
    console.log("Mulai membaca file:", file.name);

    if (file.name.endsWith(".csv")) {
        const reader = new FileReader();
        reader.onload = function(e) {
            Papa.parse(e.target.result, {
                header: false,
                skipEmptyLines: true,
                complete: function(results) {
                    console.log("Data hasil parsing CSV:", results.data);

                    // Ambil judul dari baris pertama kolom kedua
                    let title = "";
                    if (results.data.length > 0 && results.data[0].length > 1) {
                        title = results.data[0][1].trim() || "Tabel Tanpa Judul";
                    }

                    const headers = results.data[0]; // Baris pertama sebagai header
                    const rows = results.data.slice(1); // Sisa sebagai data

                    // Buat XML-like format
                    let xml_str = `<title>${title}</title><table><col_headers>`;
                    headers.forEach(header => {
                        xml_str += `<col_header>${header.trim()}</col_header>`;
                    });
                    xml_str += "</col_headers>";

                    rows.forEach(row => {
                        xml_str += "<row>";
                        row.forEach(cell => {
                            xml_str += `<cell>${cell.toString().trim()}</cell>`;
                        });
                        xml_str += "</row>";
                    });

                    xml_str += "</table>";

                    //console.log("📄 Input teks ke model idT5:", xml_str); // Debugging

                    // Preview tabel biasa
                    let html = "<strong>Tabel dari file CSV:</strong><br>";
                    html += "<table class='data-table'>";
                    results.data.forEach((row, i) => {
                        html += "<tr>";
                        row.forEach(cell => {
                            if (i === 0) {
                                html += `<th>${cell}</th>`;
                            } else {
                                html += `<td>${cell}</td>`;
                            }
                        });
                        html += "</tr>";
                    });
                    html += "</table>";
                    tablePreview.innerHTML = html;
                },
                error: function(err) {
                    console.error("Gagal membaca file CSV:", err);
                    tablePreview.innerHTML = "<strong>Gagal membaca file CSV.</strong>";
                }
            });
        };
        reader.readAsText(file);
    } 
    else if (file.name.endsWith(".xlsx") || file.name.endsWith(".xls")) {
        const reader = new FileReader();
        reader.onload = function(e) {
            const data = new Uint8Array(e.target.result);
            const workbook = XLSX.read(data, { type: "array" });
            const firstSheetName = workbook.SheetNames[0];
            const worksheet = workbook.Sheets[firstSheetName];
            const json = XLSX.utils.sheet_to_json(worksheet, { header: 1 });

            console.log("Data hasil parsing Excel:", json);

            // Ambil judul dari baris pertama kolom kedua
            let title = "";
            if (json.length > 0 && json[0].length > 1) {
                title = json[0][1].trim() || "Tabel Tanpa Judul";
            }

            const headers = json[0]; // Baris pertama sebagai header
            const rows = json.slice(1); // Sisa sebagai data

            // Buat XML-like format
            let xml_str = `<title>${title}</title><table><col_headers>`;
            headers.forEach(header => {
                xml_str += `<col_header>${header.toString().trim()}</col_header>`;
            });
            xml_str += "</col_headers>";

            rows.forEach(row => {
                xml_str += "<row>";
                row.forEach(cell => {
                    xml_str += `<cell>${cell.toString().trim()}</cell>`;
                });
                xml_str += "</row>";
            });

            xml_str += "</table>";

            console.log("📄 Input teks ke model idT5:", xml_str); // Debugging

            // Preview tabel biasa
            let html = "<strong>Tabel dari file Excel:</strong><br>";
            html += "<table class='data-table'>";
            json.forEach((row, i) => {
                html += "<tr>";
                row.forEach(cell => {
                    if (i === 0) {
                        html += `<th>${cell}</th>`;
                    } else {
                        html += `<td>${cell}</td>`;
                    }
                });
                html += "</tr>";
            });
            html += "</table>";
            tablePreview.innerHTML = html;
        };
        reader.readAsArrayBuffer(file);
    } 
    else {
        tablePreview.innerHTML = "<strong>Format file tidak didukung untuk preview.</strong>";
    }
}

function removeFile(fileName) {
    selectedFiles = selectedFiles.filter(file => file.name !== fileName);
    updateFileInfo();
}

// Form submission with API integration capability
document.getElementById('generatorForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const modelSelect = document.getElementById('modelSelect');
    console.log("Model dipilih:", modelSelect.value);  // Debugging
    
    if (selectedFiles.length === 0) {
        alert('Silakan pilih file data terlebih dahulu.');
        return;
    }
    
    if (!modelSelect.value) {
        alert('Silakan pilih model yang akan digunakan.');
        return;
    }
    
    // Show results section and loading
    resultsSection.style.display = 'block';
    loadingIndicator.style.display = 'flex';
    resultContent.style.display = 'none';
    generateBtn.disabled = true;
    
    try {
        // API Integration - Replace with actual API call
        await callAPI(selectedFiles, modelSelect.value);
    } catch (error) {
        console.error('Error:', error);
        // Fallback to simulation for demo
        setTimeout(() => {
            const dummyResult = {
                description: `Deskripsi otomatis dari model ${modelSelect.value} untuk file ${selectedFiles[0].name}`
            };
            displayResult(dummyResult); // Ini yang benar
        }, 3000);
    }
});

async function callAPI(files, model) {
    console.log("📤 Memulai callAPI...");
    console.log("🧠 Model dipilih:", model);
    console.log("📂 File yang dikirim:", files[0]);

    const formData = new FormData();
    if (files.length === 0) {
        alert('Tidak ada file yang dipilih.');
        return;
    }

    const file = files[0];
    let xml_str = "";
    let table_str = "";

    // Ambil judul dari form
    const tableTitleInput = document.getElementById("tableTitle");
    const user_title = tableTitleInput ? tableTitleInput.value.trim() : "";

    // Parsing file sesuai ekstensi
    if (file.name.endsWith(".csv")) {
        const text = await file.text();
        const parsed = Papa.parse(text, { header: false, skipEmptyLines: true }).data;

        const headers = parsed[0];
        const rows = parsed.slice(1);

        // Format XML-like hanya untuk idT5
        if (model === "idT5") {
            let title = user_title || (headers && headers.length > 1 ? headers[1].trim() : "Tabel Tanpa Judul");

            xml_str = `<title>${title}</title><table><col_headers>`;
            headers.forEach(h => xml_str += `<col_header>${h.trim()}</col_header>`);
            xml_str += "</col_headers>";

            rows.forEach(row => {
                xml_str += "<row>";
                row.forEach(cell => xml_str += `<cell>${cell.trim()}</cell>`);
                xml_str += "</row>";
            });
            xml_str += "</table>";

            console.log("📄 Input teks ke model idT5:", xml_str);
            try {
                const blob = new Blob([xml_str], { type: 'text/plain' });
                formData.append("xml_input", blob, "input.xml");
            } catch (e) {
                console.warn("⚠️ Gagal lampirkan XML-like string.");
            }
        }
        // Format biasa untuk TableGPT2 & GPT-4.1
        else {
            table_str = headers.join(": ") + "\n";
            rows.forEach(row => {
                table_str += row.join(": ") + "\n";
            });

            console.log("📄 Input teks ke model lain:", table_str);
        }
    } 
    else if (file.name.endsWith(".xlsx") || file.name.endsWith(".xls")) {
        const arrayBuffer = await file.arrayBuffer();
        const data = new Uint8Array(arrayBuffer);
        const workbook = XLSX.read(data, { type: "array" });
        const worksheet = workbook.Sheets[workbook.SheetNames[0]];
        const csvResults = XLSX.utils.sheet_to_json(worksheet, { header: 1 });

        const headers = csvResults[0];
        const rows = csvResults.slice(1);

        if (model === "idT5") {
            let title = user_title || (headers && headers.length > 1 ? headers[1].trim() : "Tabel Tanpa Judul");

            xml_str = `<title>${title}</title><table><col_headers>`;
            headers.forEach(h => xml_str += `<col_header>${h.toString().trim()}</col_header>`);
            xml_str += "</col_headers>";

            rows.forEach(row => {
                xml_str += "<row>";
                row.forEach(cell => xml_str += `<cell>${cell.toString().trim()}</cell>`);
                xml_str += "</row>";
            });
            xml_str += "</table>";

            console.log("📄 Input teks ke model idT5:", xml_str);
            try {
                const blob = new Blob([xml_str], { type: 'text/plain' });
                formData.append("xml_input", blob, "input.xml");
            } catch (e) {
                console.warn("⚠️ Gagal lampirkan XML-like string.");
            }
        } 
        else {
            table_str = headers.join(": ") + "\n";
            rows.forEach(row => {
                table_str += row.join(": ") + "\n";
            });

            console.log("📄 Input teks ke model lain:", table_str);
        }
    }

    // Lampirkan file asli dan model
    formData.append("file", file);
    formData.append("model", model);
    if (user_title) {
        formData.append("title", user_title);
    }

    try {
        const response = await fetch("https://ds.stis.ac.id/tabletotext-api/api/generate-description", {
            method: "POST",
            body: formData,
        });

        if (!response.ok) throw new Error("HTTP error");

        const result = await response.json();
        selectedFiles = Array.from(files);
        displayResult(result);
    } catch (error) {
        console.error("🔴 Error saat panggil API:", error);
        document.getElementById("descriptionResult").textContent = "Gagal menghubungi model.";
        resultContent.style.display = "block";
        loadingIndicator.style.display = "none";
    }
}

console.log("selectedFiles:", selectedFiles);
// console.log("API Result:", apiResult);

function displayResult(apiResult) {
    loadingIndicator.style.display = 'none';
    resultContent.style.display = 'block';

    const descriptionElement = document.getElementById("descriptionResult");
    descriptionElement.textContent = apiResult?.description || "Deskripsi tidak tersedia";

    const tablePreview = document.getElementById("tablePreview");
    if (selectedFiles.length > 0) {
        const file = selectedFiles[0];
        displayTablePreview(file); // Selalu tampilkan ulang tabel
    } else {
        tablePreview.innerHTML = "<strong>Tidak ada file yang diupload.</strong>";
    }

    generateBtn.disabled = false;
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}


// Fallback simulation function (untuk demo sebelum konek ke Python)
function generateDescription(model) {
    loadingIndicator.style.display = 'none';
    resultContent.style.display = 'block';
    generateBtn.disabled = false;

    const fileNames = selectedFiles.map(f => f.name).join(', ');
    const sampleDescriptions = {
        'idT5': `Deskripsi otomatis dari idT5-BPS untuk file ${fileNames}.`,
        'TableGPT2': `Deskripsi tabel dari TableGPT2 berdasarkan data ${fileNames}.`,
        'GPT4.1': `Analisis data menggunakan GPT-4.1 untuk file ${fileNames}.`
    };

    document.getElementById('descriptionResult').textContent = sampleDescriptions[model] || "Hasil dummy";
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

function copyToClipboard() {
    const description = document.getElementById('descriptionResult').textContent;
    navigator.clipboard.writeText(description).then(() => {
        const copyBtn = document.querySelector('.copy-btn');
        const originalText = copyBtn.textContent;
        copyBtn.textContent = '✅ Tersalin!';
        copyBtn.style.backgroundColor = '#10b981';
        
        setTimeout(() => {
            copyBtn.textContent = originalText;
            copyBtn.style.backgroundColor = '#6b7280';
        }, 2000);
    }).catch(() => {
        alert('Gagal menyalin ke clipboard. Silakan copy manual.');
    });
}

document.querySelector('.back-to-top').addEventListener('click', () => {
  window.scrollTo({
    top: 0,
    behavior: 'smooth'
  });
});

function downloadDescriptionAsTXT() {
    const description = document.getElementById("descriptionResult").textContent.trim();
    
    if (!description) {
        alert("Tidak ada deskripsi yang tersedia untuk diunduh.");
        return;
    }

    // Ambil nama file asli dari selectedFiles
    let filename = "deskripsi";  // Default jika tidak ada file terpilih

    if (selectedFiles.length > 0) {
        const originalFileName = selectedFiles[0].name;
        const baseName = originalFileName.split('.').slice(0, -1).join('.');  // Hilangkan ekstensi
        filename = `${baseName}_deskripsi`;
    }

    // Buat Blob dan URL
    const blob = new Blob([description], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);

    // Buat anchor dan trigger download
    const a = document.createElement("a");
    a.href = url;
    a.download = `${filename}.txt`;  // Hasil: misalnya T0007_deskripsi.txt
    document.body.appendChild(a);
    a.click();

    // Bersihkan
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

// Toggle menu mobile
document.addEventListener('DOMContentLoaded', () => {
    const menuToggle = document.getElementById('menuToggle');
    const mainNav = document.getElementById('mainNav');

    if (menuToggle && mainNav) {
        menuToggle.addEventListener('click', () => {
            mainNav.classList.toggle('active');
        });

        // Tutup menu saat klik link
        document.querySelectorAll('.nav a').forEach(link => {
            link.addEventListener('click', () => {
                mainNav.classList.remove('active');
            });
        });
    }
});