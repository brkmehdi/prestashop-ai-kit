<?php
/**
 * Image Uploader for PrestaShop 9
 * Accepts an image URL, downloads it, converts WEBP to JPEG, and uploads to PrestaShop Webservice API.
 */

if (!defined('_PS_VERSION_')) {
    // Allow direct access - this is a standalone script
}

header('Content-Type: application/json; charset=utf-8');

const UPLOAD_SECRET = 'YOUR_SECRET_KEY';
const LOG_FILE = __DIR__ . '/var/logs/image-uploader.log';
const DOWNLOAD_TIMEOUT = 30;
const ALLOWED_EXTENSIONS = ['jpg', 'jpeg', 'png', 'gif', 'webp', 'bmp'];
const ALLOWED_MIME_TYPES = [
    'image/jpeg',
    'image/png',
    'image/gif',
    'image/webp',
    'image/bmp',
];

function logMessage(string $message): void
{
    $dir = dirname(LOG_FILE);
    if (!is_dir($dir)) {
        mkdir($dir, 0755, true);
    }
    $timestamp = date('Y-m-d H:i:s');
    file_put_contents(LOG_FILE, "[$timestamp] $message\n", FILE_APPEND | LOCK_EX);
}

function respond(bool $success, array $extra = []): void
{
    $response = array_merge(['success' => $success], $extra);
    echo json_encode($response, JSON_UNESCAPED_UNICODE);
    exit;
}

function fail(string $error): void
{
    logMessage("FAIL: $error");
    respond(false, ['error' => $error]);
}

// --- Validate parameters ---

$key = $_GET['key'] ?? '';
$action = $_GET['action'] ?? '';
$productId = isset($_GET['product_id']) ? (int) $_GET['product_id'] : 0;
$imageUrl = $_GET['image_url'] ?? '';

logMessage("Request: action=$action product_id=$productId image_url=$imageUrl ip={$_SERVER['REMOTE_ADDR']}");

if (!hash_equals(UPLOAD_SECRET, $key)) {
    fail('Invalid or missing key');
}

if ($action !== 'upload') {
    fail('Invalid action. Use action=upload');
}

if ($productId <= 0) {
    fail('Missing or invalid product_id');
}

if (empty($imageUrl)) {
    fail('Missing image_url');
}

// Validate URL format
if (!filter_var($imageUrl, FILTER_VALIDATE_URL)) {
    fail('Invalid image_url format');
}

$scheme = parse_url($imageUrl, PHP_URL_SCHEME);
if (!in_array($scheme, ['http', 'https'], true)) {
    fail('image_url must use http or https');
}

// Check file extension
$path = parse_url($imageUrl, PHP_URL_PATH);
$ext = strtolower(pathinfo($path, PATHINFO_EXTENSION));
if (!in_array($ext, ALLOWED_EXTENSIONS, true)) {
    fail("File extension '$ext' is not an allowed image type");
}

// --- PrestaShop Webservice key ---

$wsKey = 'YOUR_WEBSERVICE_KEY';

// --- Download the image ---

$ch = curl_init();
curl_setopt_array($ch, [
    CURLOPT_URL => $imageUrl,
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_FOLLOWLOCATION => true,
    CURLOPT_MAXREDIRS => 5,
    CURLOPT_TIMEOUT => DOWNLOAD_TIMEOUT,
    CURLOPT_CONNECTTIMEOUT => 10,
    CURLOPT_USERAGENT => 'PrestaShop-ImageUploader/1.0',
    CURLOPT_SSL_VERIFYPEER => true,
]);

$imageData = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$contentType = curl_getinfo($ch, CURLINFO_CONTENT_TYPE);
$curlError = curl_error($ch);
curl_close($ch);

if ($imageData === false || !empty($curlError)) {
    fail("Failed to download image: $curlError");
}

if ($httpCode !== 200) {
    fail("Image download returned HTTP $httpCode");
}

// Validate content type from response
$mimeFromHeader = explode(';', $contentType)[0];
$mimeFromHeader = trim(strtolower($mimeFromHeader));
if (!in_array($mimeFromHeader, ALLOWED_MIME_TYPES, true)) {
    fail("Downloaded content is not an image (Content-Type: $mimeFromHeader)");
}

// Double-check with actual file content
$finfo = new finfo(FILEINFO_MIME_TYPE);
$detectedMime = $finfo->buffer($imageData);
if (!in_array($detectedMime, ALLOWED_MIME_TYPES, true)) {
    fail("Downloaded file is not a valid image (detected: $detectedMime)");
}

// --- Convert WEBP to JPEG if needed ---

$uploadMime = $detectedMime;

if ($detectedMime === 'image/webp') {
    logMessage("Converting WEBP to JPEG for product $productId");

    $gdImage = @imagecreatefromstring($imageData);
    if ($gdImage === false) {
        fail('Failed to decode WEBP image with GD');
    }

    ob_start();
    $result = imagejpeg($gdImage, null, 90);
    $imageData = ob_get_clean();
    imagedestroy($gdImage);

    if (!$result || empty($imageData)) {
        fail('Failed to convert WEBP to JPEG');
    }

    $uploadMime = 'image/jpeg';
    $ext = 'jpg';
    logMessage("WEBP converted to JPEG (" . strlen($imageData) . " bytes)");
}

// --- Upload to PrestaShop Webservice API ---

$tmpFile = tempnam(sys_get_temp_dir(), 'psimg_');
$tmpFilePath = $tmpFile . '.' . $ext;
rename($tmpFile, $tmpFilePath);
file_put_contents($tmpFilePath, $imageData);

$wsUrl = "https://YOUR_STORE_URL/api/images/products/$productId";

$ch = curl_init();
curl_setopt_array($ch, [
    CURLOPT_URL => $wsUrl,
    CURLOPT_POST => true,
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_USERPWD => "$wsKey:",
    CURLOPT_TIMEOUT => 60,
    CURLOPT_POSTFIELDS => [
        'image' => new CURLFile($tmpFilePath, $uploadMime, "product_$productId.$ext"),
    ],
]);

$wsResponse = curl_exec($ch);
$wsHttpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$wsError = curl_error($ch);
curl_close($ch);

// Clean up temp file
@unlink($tmpFilePath);

if ($wsResponse === false || !empty($wsError)) {
    fail("Webservice upload failed: $wsError");
}

if ($wsHttpCode < 200 || $wsHttpCode >= 300) {
    logMessage("Webservice returned HTTP $wsHttpCode: $wsResponse");
    fail("Webservice returned HTTP $wsHttpCode");
}

logMessage("SUCCESS: Image uploaded for product $productId (HTTP $wsHttpCode)");
respond(true, [
    'product_id' => $productId,
    'message' => 'Image uploaded',
]);
