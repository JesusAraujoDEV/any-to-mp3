const ffmpeg = require('fluent-ffmpeg');
const ffmpegInstaller = require('@ffmpeg-installer/ffmpeg');
const path = require('path');
const fs = require('fs');

// 1. Configuramos la ruta del binario de FFmpeg (para que funcione sin instalar nada en el OS)
ffmpeg.setFfmpegPath(ffmpegInstaller.path);

/**
 * Convierte cualquier archivo multimedia a MP3
 * @param {string} inputFile - Ruta del archivo de origen (ej: video.mp4, audio.ogg)
 * @param {string} outputFolder - Carpeta donde se guardará (opcional)
 */
const convertToMp3 = (inputFile, outputFolder = path.join(__dirname, 'output'), onProgress) => new Promise((resolve, reject) => {

    // Validar que el archivo existe
    if (!fs.existsSync(inputFile)) {
        console.error(`❌ El archivo ${inputFile} no existe.`);
        return reject(new Error('archivo no existe'));
    }

    // Crear carpeta de salida si no existe
    if (!fs.existsSync(outputFolder)){
        fs.mkdirSync(outputFolder, { recursive: true });
    }

    // Obtener el nombre del archivo sin la extensión original
    const fileName = path.parse(inputFile).name;
    const outputPath = path.join(outputFolder, `${fileName}.mp3`);

    console.log(`🔄 Iniciando conversión: ${inputFile} -> ${outputPath}`);

    // 2. Configuración de FFmpeg
    ffmpeg(inputFile)
        .toFormat('mp3')
        // Opcional: Ajustar calidad de audio (128k, 192k, 320k)
        .audioBitrate('192k') 
        .audioChannels(2) // Estéreo
        
        // Eventos para monitorear el proceso
        .on('progress', (progress) => {
            // Nota: 'percent' puede ser indefinido en algunos formatos, usamos timemark como respaldo
            const percent = progress.percent ? progress.percent.toFixed(2) : 'calculando';
            if (onProgress) onProgress(progress.percent || 0);
            else process.stdout.write(`⏳ Procesando: ${percent}% completado... \r`);
        })
        .on('error', (err) => {
            console.error(`\n❌ Error al convertir: ${err.message}`);
            reject(err);
        })
        .on('end', () => {
            console.log(`\n✅ Conversión completada exitosamente: ${outputPath}`);
            resolve(outputPath);
        })

        // 3. Guardar archivo
        .save(outputPath);
});

module.exports = { convertToMp3 };

// --- USO: node script.js "ruta\al\archivo.mkv" [otra.mp4 ...] ---
if (require.main === module) {
const files = process.argv.slice(2);

if (files.length === 0) {
    console.error('Uso: node script.js "ruta\\al\\archivo.mkv" [otro.mp4 ...]');
    console.error('Los .mp3 salen en la carpeta output/ del conversor.');
    process.exit(1);
}

// Ordena output/ en ANIO/mes/{audio,texto}/ tras convertir (ordenar_output.py).
const ordenarOutput = () => {
    try {
        const { spawnSync } = require('child_process');
        const py = process.platform === 'win32' ? 'python' : 'python3';
        console.log('🗂️  Ordenando output/ por fecha...');
        spawnSync(py, [path.join(__dirname, 'ordenar_output.py')], { stdio: 'inherit' });
    } catch (e) {
        console.error(`(no se pudo ordenar output/: ${e.message})`);
    }
};

(async () => {
    let fallos = 0;
    for (const f of files) {
        try {
            await convertToMp3(f);
        } catch {
            fallos++;
        }
    }
    if (fallos < files.length) ordenarOutput(); // hubo al menos una conversion
    process.exit(fallos ? 1 : 0);
})();
}
