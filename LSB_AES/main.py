import os

import LSB as lsb
import AES as Cipher

INPUT_DIR = "input"
OUTPUT_DIR = "output"
PLS_DIR = "PLS files"


def ensureDirs():
    for d in (INPUT_DIR, OUTPUT_DIR, PLS_DIR):
        os.makedirs(d, exist_ok=True)


def listFiles(directory):
    return sorted(
        f for f in os.listdir(directory)
        if os.path.isfile(os.path.join(directory, f)) and f != ".gitkeep"
    )


def bulkEncrypt():
    images = listFiles(INPUT_DIR)
    if not images:
        print(f"No images found in '{INPUT_DIR}'.")
        return

    secretMessage = input("Enter the secret message:\n")
    aesPassword = input("Password:\n")
    plsPassword = input("Insert password for PLS encryption:\n")

    encodedMessage = Cipher.encrypt(secretMessage, aesPassword)

    print(f"\nEncrypting {len(images)} image(s) from '{INPUT_DIR}'...\n")

    for filename in images:
        inputPath = os.path.join(INPUT_DIR, filename)
        outputPath = os.path.join(OUTPUT_DIR, filename)
        plsPath = os.path.join(PLS_DIR, filename + ".pls")
        plsEncPath = os.path.join(PLS_DIR, filename + ".pls.enc")

        try:
            lsb.LsbEncoding(inputPath, outputPath, plsPath, plsEncPath, encodedMessage, plsPassword)
            print(f"Encoded: {filename} -> {outputPath}")
        except Exception as e:
            print(f"Failed to encode {filename}: {e}")

    print()


def bulkDecrypt():
    stegoImages = listFiles(OUTPUT_DIR)
    if not stegoImages:
        print(f"No images found in '{OUTPUT_DIR}'.")
        return

    plsPassword = input("Enter the PLS password:\n")
    aesPassword = input("Enter the password:\n")

    print(f"\nDecrypting {len(stegoImages)} image(s) from '{OUTPUT_DIR}'...\n")

    for filename in stegoImages:
        stegoPath = os.path.join(OUTPUT_DIR, filename)
        plsEncPath = os.path.join(PLS_DIR, filename + ".pls.enc")
        decryptedPlsPath = os.path.join(PLS_DIR, filename + ".pls.out")

        if not os.path.exists(plsEncPath):
            print(f"Skipping {filename}: no matching PLS file found.")
            continue

        try:
            decodedText = lsb.LsbDecoding(stegoPath, plsEncPath, decryptedPlsPath, plsPassword)
            finalMessage = Cipher.decrypt(decodedText, aesPassword)
            print(f"Decoded {filename}: {finalMessage}")
        except Exception as e:
            print(f"Failed to decode {filename}: {e}")

    print()


def main():
    ensureDirs()
    select = input("Enter E for Encoding, D for Decoding:\n")
    if select == 'E':
        bulkEncrypt()
    elif select == 'D':
        bulkDecrypt()
    else:
        print("Invalid selection.")


main()
