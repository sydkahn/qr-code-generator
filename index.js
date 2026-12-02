const QRCode = require('qrcode');
const fs = require('fs');
const path = require('path');

/**
 * Generates a QR code from the given text and saves it as a PNG image.
 *
 * @param {string} text - The text or URL to encode in the QR code.
 * @param {string} outputFile - Path to the output PNG file.
 * @param {object} options - QR code options (size, margin, color, etc.)
 */
async function generateQRCode(text, outputFile, options = {}) {
  const defaultOptions = {
    type: 'png',
    quality: 0.92,
    margin: 2,
    color: {
      dark: '#000000', // QR code module color
      light: '#FFFFFF', // Background color
    },
    width: options.width || 300, // image width in pixels
  };

  const mergedOptions = { ...defaultOptions, ...options };

  try {
    const qrDataUrl = await QRCode.toDataURL(text, mergedOptions);

    // Convert data URL to a Buffer and write to file
    const base64Data = qrDataUrl.replace(/^data:image\/png;base64,/, '');
    const buffer = Buffer.from(base64Data, 'base64');

    fs.writeFileSync(outputFile, buffer);
    console.log(`QR code created successfully: ${outputFile}`);
    console.log(`Encoded content: ${text}`);
  } catch (err) {
    console.error('Error generating QR code:', err.message);
    process.exit(1);
  }
}

// CLI entry point
function main() {
  const args = process.argv.slice(2);

  // Show help if no arguments or --help / -h
  if (args.length === 0 || args.includes('--help') || args.includes('-h')) {
    printHelp();
    process.exit(0);
  }

  let text = null;
  let outputFile = 'qrcode.png';
  let width = 300;
  let margin = 2;

  for (let i = 0; i < args.length; i++) {
    const arg = args[i];

    switch (arg) {
      case '-o':
      case '--output':
        outputFile = args[++i];
        break;
      case '-w':
      case '--width':
        width = parseInt(args[++i], 10);
        break;
      case '-m':
      case '--margin':
        margin = parseInt(args[++i], 10);
        break;
      default:
        // Treat as the text/URL to encode (only the first positional arg)
        if (text === null) {
          text = arg;
        } else {
          console.error(`Error: Unexpected argument "${arg}".`);
          printHelp();
          process.exit(1);
        }
    }
  }

  if (!text) {
    console.error('Error: No text or URL provided to encode.');
    printHelp();
    process.exit(1);
  }

  // Ensure output directory exists
  const outputDir = path.dirname(outputFile);
  if (outputDir && !fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true });
  }

  generateQRCode(text, outputFile, { width, margin });
}

function printHelp() {
  console.log(`
QR Code Generator
=================

Usage:
  node index.js <text or URL> [options]

Options:
  -o, --output <file>   Output PNG file path (default: qrcode.png)
  -w, --width <px>      Image width in pixels (default: 300)
  -m, --margin <px>     Quiet zone margin around the QR code (default: 2)
  -h, --help            Show this help message

Examples:
  node index.js "https://example.com"
  node index.js "Hello, World!" -o myqr.png -w 500
  node index.js "WiFi:S:MyNetwork;T:WPA;P:password;;" -o wifi.png
`);
}

main();
