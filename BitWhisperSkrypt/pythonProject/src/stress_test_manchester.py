import multiprocessing
import math
import time
import random
from datetime import datetime
from bitarray import bitarray


def print_timestamp(message):
    """Wyświetla wiadomość z timestampem"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")


def stress_cpu_hard(duration, process_id):
    """Obciąża CPU intensywnymi obliczeniami matematycznymi"""
    print_timestamp(f"🔥 CPU Proces {process_id} ROZPOCZYNA pracę ({duration}s)")
    start = time.time()

    while time.time() - start < duration:
        for i in range(1, 5000000):
            if i % 1000 == 0 and time.time() - start >= duration:
                break

            x = math.sqrt(i) * math.sin(i) * math.cos(i) * math.tan(i)
            x += math.pow(i, 0.5) * math.log(i) * math.exp(i % 10)
            x += math.factorial(i % 10)
            x += random.random() * i
            s = str(i) * 100
            _ = s[::-1]

    elapsed = time.time() - start
    print_timestamp(f"✅ CPU Proces {process_id} ZAKOŃCZYŁ pracę (rzeczywisty czas: {elapsed:.1f}s)")


def stress_gpu_nvidia(duration, process_id):
    """Obciąża GPU NVIDIA RTX 2060 używając CUDA"""
    try:
        import torch

        if not torch.cuda.is_available():
            print_timestamp("❌ CUDA niedostępna - sprawdź instalację PyTorch z CUDA")
            return

        device = torch.device('cuda:0')
        print_timestamp(f"🔥 GPU Proces {process_id} ROZPOCZYNA pracę ({duration}s)")

        start = time.time()

        while time.time() - start < duration:
            size = 10000
            a = torch.randn(size, size, device=device, dtype=torch.float32)
            b = torch.randn(size, size, device=device, dtype=torch.float32)

            c = torch.matmul(a, b)
            c = torch.matmul(c, a)

            c = torch.sin(c) * torch.cos(c) + torch.tan(c * 0.1)
            c = torch.exp(c * 0.01) + torch.log(torch.abs(c) + 1)
            c = torch.sqrt(torch.abs(c))

            d = torch.matmul(c, c.T)
            d = torch.pow(d, 2)

            batch_size = 128
            x = torch.randn(batch_size, 3, 256, 256, device=device)

            conv1 = torch.nn.Conv2d(3, 64, kernel_size=7, stride=2, padding=3).to(device)
            conv2 = torch.nn.Conv2d(64, 128, kernel_size=5, stride=2, padding=2).to(device)
            conv3 = torch.nn.Conv2d(128, 256, kernel_size=3, stride=2, padding=1).to(device)

            x = conv1(x)
            x = torch.relu(x)
            x = conv2(x)
            x = torch.relu(x)
            x = conv3(x)
            x = torch.relu(x)

            bn = torch.nn.BatchNorm2d(256).to(device)
            x = bn(x)

            del a, b, c, d, x, conv1, conv2, conv3, bn
            torch.cuda.empty_cache()

        print_timestamp(f"✅ GPU Proces {process_id} ZAKOŃCZYŁ pracę")

    except Exception as e:
        print_timestamp(f"❌ Błąd przy obciążaniu GPU: {e}")


def stress_test(stressTime):
    """Uruchamia procesy obciążające CPU i GPU"""
    processes = []
    
    for i in range(num_cores):
        p = multiprocessing.Process(target=stress_cpu_hard, args=(stressTime, i + 1))
        p.start()
        processes.append(p)

    for i in range(2):
        gpu_process = multiprocessing.Process(target=stress_gpu_nvidia, args=(stressTime, i + 1))
        gpu_process.start()
        processes.append(gpu_process)
        time.sleep(0.5)

    for p in processes:
        p.join()


def manchester_encode(bits):
    """
    Koduje bity używając kodowania Manchester:
    - Bit 1: CHŁODZENIE (0) → GRZANIE (1)  
    - Bit 0: GRZANIE (1) → CHŁODZENIE (0)
    
    Zwraca listę kroków (0=chłodzenie, 1=grzanie) z połową czasu dla każdego
    """
    encoded = []
    for bit in bits:
        if bit == 1:
            # Bit 1: najpierw chłodzenie, potem grzanie
            encoded.append(0)  # pierwsza połowa: chłodzenie
            encoded.append(1)  # druga połowa: grzanie (↑ wzrost = 1)
        else:
            # Bit 0: najpierw grzanie, potem chłodzenie  
            encoded.append(1)  # pierwsza połowa: grzanie
            encoded.append(0)  # druga połowa: chłodzenie (↓ spadek = 0)
    
    return encoded


if __name__ == "__main__":

    # Oryginalna wiadomość
    bits = bitarray('1011001') + bitarray('000')  # z markerem końca
    
    # Kodowanie Manchester
    manchester_bits = manchester_encode(bits)

    num_cores = multiprocessing.cpu_count() - 2
    if num_cores < 1:
        num_cores = 1

    print("\n" + "=" * 70)
    print("🎯 BITWHISPER Z KODOWANIEM MANCHESTER")
    print("=" * 70)
    print(f"Oryginalna wiadomość: {bits}")
    print(f"Długość: {len(bits)} bitów")
    print(f"\nKodowanie Manchester (każdy bit = 2 półokresy):")
    print(f"  Bit 1 = CHŁODZENIE → GRZANIE (wzrost temp)")
    print(f"  Bit 0 = GRZANIE → CHŁODZENIE (spadek temp)")
    print(f"\nZakodowana sekwencja ({len(manchester_bits)} półokresów):")
    
    # Wyświetl zakodowaną sekwencję
    for i in range(0, len(manchester_bits), 2):
        bit_idx = i // 2
        half1 = "CHŁODŹ" if manchester_bits[i] == 0 else "GRZEJ "
        half2 = "CHŁODŹ" if manchester_bits[i+1] == 0 else "GRZEJ "
        direction = "↑" if manchester_bits[i] < manchester_bits[i+1] else "↓"
        original = bits[bit_idx]
        print(f"  Bit {bit_idx+1} ({original}): {half1} → {half2}  {direction}")
    
    print(f"\nCzas transmisji: {len(manchester_bits) * 45}s = {len(manchester_bits) * 45 / 60:.1f} min")
    print(f"Liczba rdzeni CPU: {num_cores}")
    print("=" * 70 + "\n")

    # Test wstępny - sygnał synchronizacyjny
    print_timestamp(f"🚀 START - SYGNAŁ SYNCHRONIZACYJNY (150s)")
    stress_test(150)
    print_timestamp(f"✅ SYGNAŁ SYNCHRONIZACYJNY ZAKOŃCZONY\n")

    # Przerwa przed rozpoczęciem transmisji
    print_timestamp(f"⏸️ PRZERWA PRZED TRANSMISJĄ: 90s")
    time.sleep(90)
    print_timestamp(f"✅ PRZERWA ZAKOŃCZONA\n")

    # Transmisja zakodowana Manchester
    for idx, half_bit in enumerate(manchester_bits):
        cycle = idx + 1
        bit_number = (idx // 2) + 1
        half_number = (idx % 2) + 1
        
        if half_bit == 1:
            print_timestamp(f"🔥 Krok {cycle}/{len(manchester_bits)} (Bit {bit_number}/2-{half_number}): GRZANIE (45s)")
            stress_test(45)
        else:
            print_timestamp(f"❄️ Krok {cycle}/{len(manchester_bits)} (Bit {bit_number}/2-{half_number}): CHŁODZENIE (45s)")
            time.sleep(45)
            print_timestamp(f"✅ CHŁODZENIE ZAKOŃCZONE")

        # Krótka przerwa między półokresami (opcjonalnie)
        # time.sleep(5)  # można dodać dla stabilności

    print("\n" + "=" * 70)
    print_timestamp("🏁 TRANSMISJA MANCHESTER ZAKOŃCZONA")
    print("=" * 70)
