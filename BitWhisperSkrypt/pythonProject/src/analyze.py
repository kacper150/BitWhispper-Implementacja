import csv
import matplotlib.pyplot as plt
import numpy as np

# Wczytaj dane z CSV
temps = []
with open('CPUTemps.csv', 'r', encoding='utf-8') as f:
    reader = csv.reader(f, delimiter=';')
    for row in reader:
        if len(row) >= 2:
            try:
                temp = float(row[1])
                if temp > 0:
                    temps.append(temp)
            except:
                pass

print(f"Wczytano {len(temps)} pomiarów temperatury")

# Parametry BitWhisper
total_bits = 7
samples_per_bit = len(temps) // total_bits  # ~132 pomiary na bit
stress_samples = int(samples_per_bit * 0.3)  # pierwsze 30% to transmisja

# Dekoduj bity
threshold = 65  # próg dekodowania w °C
decoded_bits = []
bit_stats = []

print("\n" + "=" * 70)
print("ANALIZA BITWHISPER - Dekodowanie ukrytej wiadomości")
print("=" * 70)

for i in range(total_bits):
    start_idx = i * samples_per_bit
    stress_end_idx = start_idx + stress_samples

    stress_temps = temps[start_idx:stress_end_idx]

    if stress_temps:
        stress_avg = np.mean(stress_temps)
        stress_max = np.max(stress_temps)
        stress_min = np.min(stress_temps)

        # Dekoduj bit
        bit = 1 if stress_avg > threshold else 0
        decoded_bits.append(bit)

        bit_stats.append({
            'bit': bit,
            'avg': stress_avg,
            'max': stress_max,
            'min': stress_min,
            'start': start_idx,
            'stress_end': stress_end_idx
        })

        print(f"\nBit {i}: {bit}")
        print(f"  Temperatura stress: śr={stress_avg:.1f}°C, max={stress_max:.1f}°C, min={stress_min:.1f}°C")
        print(f"  Interpretacja: {'🔥 GPU obciążone (bit=1)' if bit == 1 else '❄️  GPU w spoczynku (bit=0)'}")

# Konwertuj na wiadomość
binary_string = ''.join(map(str, decoded_bits))
decimal_value = int(binary_string, 2)

print("\n" + "=" * 70)
print("WYNIK DEKODOWANIA:")
print("=" * 70)
print(f"Sekwencja binarna:  {binary_string}")
print(f"Wartość dziesiętna: {decimal_value}")

if 32 <= decimal_value <= 126:
    ascii_char = chr(decimal_value)
    print(f"Znak ASCII:         '{ascii_char}'")
else:
    print(f"Wartość:            {decimal_value} (0x{decimal_value:02X})")

print("=" * 70)

# Wykres 1: Temperatura przez cały test
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))

# Główny wykres
ax1.plot(temps, color='purple', linewidth=1.5, label='Temperatura GPU')
ax1.axhline(y=threshold, color='orange', linestyle='--', linewidth=2, label=f'Próg dekodowania ({threshold}°C)')

# Zaznacz granice bitów (linie pionowe na końcu każdego bitu)
colors = ['red', 'blue']
for i, stat in enumerate(bit_stats):
    color = colors[stat['bit']]
    # Linia na końcu całego segmentu bitu (bez paddingu)
    bit_end = stat['start'] + samples_per_bit
    if i < len(bit_stats) - 1:  # Nie rysuj linii po ostatnim bicie
        ax1.axvline(x=bit_end, color='darkgray', linestyle='--', linewidth=2, alpha=0.7)

    # Dodaj etykietę bitu (na środku całego segmentu)
    mid_point = stat['start'] + samples_per_bit / 2
    ax1.text(mid_point, 92, str(stat['bit']),
             fontsize=16, fontweight='bold', color=color,
             ha='center', va='bottom')

ax1.set_xlabel('Pomiar # (co 3s)', fontsize=12)
ax1.set_ylabel('Temperatura GPU (°C)', fontsize=12)
ax1.set_title('BitWhisper Attack - Ukryty kanał komunikacji przez temperaturę GPU', fontsize=14, fontweight='bold')
ax1.legend(loc='upper right')
ax1.grid(True, alpha=0.3)
ax1.set_ylim(40, 95)

# Wykres 2: Porównanie bitów
bit_positions = [f"Bit {i}" for i in range(total_bits)]
stress_avgs = [stat['avg'] for stat in bit_stats]
bit_values = [stat['bit'] for stat in bit_stats]

bars = ax2.bar(bit_positions, stress_avgs,
               color=['red' if b == 1 else 'blue' for b in bit_values],
               alpha=0.7, edgecolor='black', linewidth=1.5)

ax2.axhline(y=threshold, color='orange', linestyle='--', linewidth=2, label=f'Próg {threshold}°C')
ax2.set_ylabel('Średnia temperatura (°C)', fontsize=12)
ax2.set_xlabel('Pozycja bitu', fontsize=12)
ax2.set_title('Porównanie temperatur - dekodowanie bitów', fontsize=14, fontweight='bold')
ax2.legend()
ax2.grid(True, alpha=0.3, axis='y')

# Dodaj wartości na słupkach
for i, (bar, stat) in enumerate(zip(bars, bit_stats)):
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width() / 2., height + 1,
             f"{stat['avg']:.1f}°C\n[{stat['bit']}]",
             ha='center', va='bottom', fontweight='bold', fontsize=10)

plt.tight_layout()
plt.savefig('bitwhisper_analysis.png', dpi=300, bbox_inches='tight')
print(f"\n✅ Wykres zapisany jako: bitwhisper_analysis.png")
plt.show()

# Dodatkowe statystyki
print("\n" + "=" * 70)
print("STATYSTYKI TRANSMISJI:")
print("=" * 70)
print(f"Całkowity czas transmisji:  ~{len(temps) * 3 / 60:.1f} minut")
print(f"Przepustowość:              ~{7 / (len(temps) * 3 / 60):.3f} bit/min")
print(f"Temperatura min:            {min(temps):.1f}°C")
print(f"Temperatura max:            {max(temps):.1f}°C")
print(f"Temperatura średnia:        {np.mean(temps):.1f}°C")
print("=" * 70)