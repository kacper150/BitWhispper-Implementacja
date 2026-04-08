import multiprocessing
import math
import time
import random
from bitarray import bitarray

def stress_cpu_hard(duration):
    start = time.time()
    """Obciąża CPU intensywnymi obliczeniami matematycznymi"""
    while time.time() - start < duration:
        for i in range(1, 50000000):
            x = math.sqrt(i) * math.sin(i) * math.cos(i) * math.tan(i)
            x += math.pow(i, 0.5) * math.log(i) * math.exp(i % 10)
            x += math.factorial(i % 10)
            x += random.random() * i
            s = str(i) * 100
            _ = s[::-1]


def stress_gpu_nvidia(duration):
    """Obciąża GPU NVIDIA RTX 2060 używając CUDA"""
    try:
        import torch

        if not torch.cuda.is_available():
            print("CUDA niedostępna - sprawdź instalację PyTorch z CUDA")
            return

        device = torch.device('cuda:0')
        print(f"Obciążanie GPU: {torch.cuda.get_device_name(0)}")
        print(f"Pamięć GPU: {torch.cuda.get_device_properties(0).total_memory / 1024 ** 3:.1f} GB")

        start = time.time()

        # Dostosowane do RTX 2060 (6GB VRAM)
        while time.time() - start < duration:
            # Duże operacje macierzowe
            size = 10000
            a = torch.randn(size, size, device=device, dtype=torch.float32)
            b = torch.randn(size, size, device=device, dtype=torch.float32)

            # Mnożenie macierzy (bardzo obciążające)
            c = torch.matmul(a, b)
            c = torch.matmul(c, a)

            # Operacje matematyczne
            c = torch.sin(c) * torch.cos(c) + torch.tan(c * 0.1)
            c = torch.exp(c * 0.01) + torch.log(torch.abs(c) + 1)
            c = torch.sqrt(torch.abs(c))

            # Dodatkowe operacje macierzowe
            d = torch.matmul(c, c.T)
            d = torch.pow(d, 2)

            # Neural network operations (obciążające Tensor Cores w RTX)
            batch_size = 128
            x = torch.randn(batch_size, 3, 256, 256, device=device)

            # Konwolucje (wykorzystują Tensor Cores)
            conv1 = torch.nn.Conv2d(3, 64, kernel_size=7, stride=2, padding=3).to(device)
            conv2 = torch.nn.Conv2d(64, 128, kernel_size=5, stride=2, padding=2).to(device)
            conv3 = torch.nn.Conv2d(128, 256, kernel_size=3, stride=2, padding=1).to(device)

            x = conv1(x)
            x = torch.relu(x)
            x = conv2(x)
            x = torch.relu(x)
            x = conv3(x)
            x = torch.relu(x)

            # Batch normalization
            bn = torch.nn.BatchNorm2d(256).to(device)
            x = bn(x)

            # Zwolnienie pamięci
            del a, b, c, d, x, conv1, conv2, conv3, bn
            torch.cuda.empty_cache()

    except ImportError:
        print("PyTorch nie jest zainstalowany!")
        print("Zainstaluj PyTorch z CUDA:")
        print("pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")
    except RuntimeError as e:
        if "out of memory" in str(e):
            print("Brak pamięci GPU - zmniejszam obciążenie...")
            torch.cuda.empty_cache()
            time.sleep(0.1)
        else:
            print(f"Błąd GPU: {e}")
    except Exception as e:
        print(f"Błąd przy obciążaniu GPU: {e}")


def monitor_gpu():
    """Monitoruje stan GPU co 5 sekund"""
    try:
        import torch

        while True:
            if torch.cuda.is_available():
                memory_allocated = torch.cuda.memory_allocated(0) / 1024 ** 3
                memory_reserved = torch.cuda.memory_reserved(0) / 1024 ** 3
                print(f"\r[GPU] Pamięć: {memory_allocated:.2f}GB / {memory_reserved:.2f}GB używane", end='', flush=True)
            time.sleep(5)
    except:
        pass


def stress_test(stressTime):
    processes = []
    # Uruchom procesy obciążające CPU
    for i in range(num_cores):
        p = multiprocessing.Process(target=stress_cpu_hard, args=(stressTime,))
        p.start()
        processes.append(p)
        print(f"✓ Proces CPU {i + 1}/{num_cores} uruchomiony")

    # Uruchom 2 procesy GPU dla maksymalnego obciążenia RTX 2060
    print(f"\nUruchamianie obciążania GPU NVIDIA RTX 2060...")

    for i in range(2):
        gpu_process = multiprocessing.Process(target=stress_gpu_nvidia, args=(stressTime,))
        gpu_process.start()
        processes.append(gpu_process)
        print(f"✓ Proces GPU {i + 1}/2 uruchomiony")
        time.sleep(0.5)  # Małe opóźnienie między procesami

    # Uruchom monitor GPU
    monitor_process = multiprocessing.Process(target=monitor_gpu)
    monitor_process.daemon = True
    monitor_process.start()

    for p in processes:
        p.join()

if __name__ == "__main__":


    bits = bitarray('1011001') + bitarray('111')

    # Oblicz liczbę procesów CPU
    num_cores = multiprocessing.cpu_count() - 2
    if num_cores < 1:
        num_cores = 1

    print(f"Uruchamianie {num_cores} procesów CPU...\n")

    stress_test(150)


    for bit in bits:
        if bit == 1:
            stress_test(90)
        else:
            time.sleep(90)
        time.sleep(180)

