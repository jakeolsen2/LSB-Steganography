import os
import time as t

import psutil

import LSB as lsb
import AES as Cipher
import Manipulate as manip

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


def chooseManipulation():
    options = ["None"] + list(manip.MANIPULATIONS)
    print("Choose a manipulation:")
    for i, name in enumerate(options):
        print(f"  {i}: {name}")
    choice = input("Pick a number (Enter for None):\n").strip()
    if choice.isdigit() and 0 < int(choice) < len(options):
        return options[int(choice)]
    return None

def bulkEncrypt():
    images = listFiles(INPUT_DIR)
    if not images:
        print(f"No images found in '{INPUT_DIR}'.")
        return

    secretMessage = input("Enter the secret message:\n")
    aesPassword = input("Password:\n")
    plsPassword = input("Insert password for PLS encryption:\n")

    manipulation = chooseManipulation()
    encodedMessage = Cipher.encrypt(secretMessage, aesPassword)

    print(f"\nEncrypting {len(images)} image(s) from '{INPUT_DIR}'...\n")

    process = psutil.Process()
    process.cpu_percent()
    totalTimeStart = t.perf_counter()

    for filename in images:
        inputPath = os.path.join(INPUT_DIR, filename)
        outputPath = os.path.join(OUTPUT_DIR, filename)
        plsPath = os.path.join(PLS_DIR, filename + ".pls")
        plsEncPath = os.path.join(PLS_DIR, filename + ".pls.enc")

        try:
            lsb.LsbEncoding(inputPath, outputPath, plsPath, plsEncPath, encodedMessage, plsPassword)
            manipPath = os.path.join(PLS_DIR, filename + ".manip")
            if manipulation:
                manip.apply_in_place(manipulation, outputPath)
                with open(manipPath, "w") as f:
                    f.write(manipulation)
            elif os.path.exists(manipPath):
                os.remove(manipPath)
            print(f"Encoded: {filename} -> {outputPath}")
        except Exception as e:
            print(f"Failed to encode {filename}: {e}")

    totalTime = t.perf_counter() - totalTimeStart
    totalCpuPercent = process.cpu_percent()
    print(f"\nTotal: time: {totalTime:.4f}s, cpu: {totalCpuPercent:.1f}%")
    print()


def bulkDecrypt():
    stegoImages = listFiles(OUTPUT_DIR)
    if not stegoImages:
        print(f"No images found in '{OUTPUT_DIR}'.")
        return

    plsPassword = input("Enter the PLS password:\n")
    aesPassword = input("Enter the password:\n")
    expected = input("Original message, to check decoded text against (Enter to skip):\n")

    print(f"\nDecrypting {len(stegoImages)} image(s) from '{OUTPUT_DIR}'...\n")

    process = psutil.Process()
    process.cpu_percent()
    totalTimeStart = t.perf_counter()

    successes = 0

    for filename in stegoImages:
        stegoPath = os.path.join(OUTPUT_DIR, filename)
        plsEncPath = os.path.join(PLS_DIR, filename + ".pls.enc")
        decryptedPlsPath = os.path.join(PLS_DIR, filename + ".pls.out")

        if not os.path.exists(plsEncPath):
            print(f"Skipping {filename}: no matching PLS file found.")
            continue

        manipPath = os.path.join(PLS_DIR, filename + ".manip")
        manipulation = None
        if os.path.exists(manipPath):
            with open(manipPath) as f:
                manipulation = f.read().strip()
        try:
            
            source = manip.undo_to_buffer(manipulation, stegoPath) if manipulation else stegoPath
            decodedText = lsb.LsbDecoding(source, plsEncPath, decryptedPlsPath, plsPassword)
            finalMessage = Cipher.decrypt(decodedText, aesPassword)
            if expected and finalMessage != expected:
                print(f"Decoded {filename} but message does not match: {finalMessage!r}")
            else:
                successes += 1
                print(f"Decoded {filename}: {finalMessage}")
        except Exception as e:
            print(f"Failed to decode {filename}: {e}")

    totalTime = t.perf_counter() - totalTimeStart
    totalCpuPercent = process.cpu_percent()
    rate = 100 * successes / len(stegoImages)
    print(f"\nSuccessfully decrypted: {successes}/{len(stegoImages)} ({rate:.1f}%)")
    print(f"Total: time: {totalTime:.4f}s, cpu: {totalCpuPercent:.1f}%")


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
