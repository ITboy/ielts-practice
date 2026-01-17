// download https://ynwac.com/rwu/{index}.mp3, index from 1 to 180 and put them in audio/ folder
const https = require('https');
const fs = require('fs');
const path = require('path');

const baseUrl = 'https://ynwac.com/rwu/';
const outputDir = path.join(__dirname, 'audio');

// Create the output directory if it doesn't exist
if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir);
}

const downloadAudio = (index) => {
    return new Promise((resolve, reject) => {
        const url = `${baseUrl}${index}.mp3`;
        const filePath = path.join(outputDir, `${index}.mp3`);
        const file = fs.createWriteStream(filePath);

        https.get(url, (response) => {
            if (response.statusCode === 200) {
                response.pipe(file);
                file.on('finish', () => {
                    file.close(() => {
                        console.log(`Downloaded: ${index}.mp3`);
                        resolve();
                    });
                });
            } else {
                fs.unlink(filePath, () => {}); // Delete the file async if exists
                console.log(`Failed to download: ${index}.mp3 (Status Code: ${response.statusCode})`);
                resolve(); // Resolve to continue with next download
            }
        }).on('error', (err) => {
            fs.unlink(filePath, () => {}); // Delete the file async if exists
            console.log(`Error downloading: ${index}.mp3 (${err.message})`);
            resolve(); // Resolve to continue with next download
        });
    });
};

const downloadAllAudio = async () => {
    for (let i = 1; i <= 180; i++) {
        await downloadAudio(i);
    }
    console.log('All downloads completed.');
};

downloadAllAudio();
