import numpy as np
from PIL import Image


def image_encrypt_decrypt(img_array, block_size=32, seed=1234, mode='encrypt'):
    h, w, c = img_array.shape

    # Trim to fit blocks
    h_trim = (h // block_size) * block_size
    w_trim = (w // block_size) * block_size
    img_array = img_array[:h_trim, :w_trim]

    h_blocks = h_trim // block_size
    w_blocks = w_trim // block_size
    total_blocks = h_blocks * w_blocks

    # Split into blocks
    blocks = []
    for i in range(h_blocks):
        for j in range(w_blocks):
            block = img_array[
                i*block_size:(i+1)*block_size,
                j*block_size:(j+1)*block_size
            ]
            blocks.append(block)

    blocks = np.array(blocks)

    # Generate permutation
    rng = np.random.default_rng(seed)
    perm = np.arange(total_blocks)
    rng.shuffle(perm)

    if mode == 'decrypt':
        perm = np.argsort(perm)

    # Apply permutation
    permuted_blocks = blocks[perm]

    # Shift blocks
    shifted_blocks = []
    for idx, block in enumerate(permuted_blocks):
        shift = perm[idx] % block_size

        if mode == 'encrypt':
            shifted = np.roll(block, shift, axis=0)
            shifted = np.roll(shifted, shift, axis=1)
        else:
            shifted = np.roll(block, -shift, axis=0)
            shifted = np.roll(shifted, -shift, axis=1)

        shifted_blocks.append(shifted)

    shifted_blocks = np.array(shifted_blocks)

    # Rebuild image
    result = np.zeros_like(img_array)

    idx = 0
    for i in range(h_blocks):
        for j in range(w_blocks):
            result[
                i*block_size:(i+1)*block_size,
                j*block_size:(j+1)*block_size
            ] = shifted_blocks[idx]
            idx += 1

    return result


# ======== FILE HANDLING (PIL) ========

def load_image(path):
    img = Image.open(path).convert("RGB")
    return np.array(img)


def save_image(array, path):
    img = Image.fromarray(array.astype(np.uint8))
    img.save(path)


# ======== USAGE ========

img = load_image("C:\\Users\\HP\\Desktop\\Labs\\UAV_Encr_Decr\\input.jpg")

enc = image_encrypt_decrypt(img, block_size=32, seed=44257, mode='encrypt')
save_image(enc, "C:\\Users\\HP\\Desktop\\Labs\\UAV_Encr_Decr\\encrypted.png")

dec = image_encrypt_decrypt(enc, block_size=32, seed=44257, mode='decrypt')
save_image(dec, "decrypted.png")