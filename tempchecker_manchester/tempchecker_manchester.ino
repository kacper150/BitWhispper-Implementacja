#include <DallasTemperature.h>
#include <OneWire.h>

int temp_sensor = 5;
float temperature = 0;
float previousTemp = 125;

bool started = false;
String sequence = "";

OneWire oneWirePin(temp_sensor);
DallasTemperature sensors(&oneWirePin);

void setup() {
  Serial.begin(9600);
  sensors.begin();
  Serial.println("BitWhisper Manchester Receiver Ready");
}

void loop() {
  sensors.requestTemperatures();
  temperature = sensors.getTempCByIndex(0);
  
  Serial.print("Baseline Temperature: ");
  Serial.println(temperature);

  // Wykryj początkowy sygnał synchronizacyjny (wzrost temp)
  if(temperature > previousTemp + 0.5 && !started) {  
    Serial.println("=== THERMAL SIGNATURE DETECTED ===");
    Serial.println("Waiting 240s for transmission start...");
    started = true;
    delay(240000);  // 150s sygnał + 90s przerwa = 240s
  }

  previousTemp = temperature;

  if(started) {
    // KODOWANIE MANCHESTER: Mierzymy 2 półokresy dla każdego bitu
    
    Serial.print("==== Reading bit ");
    Serial.print(sequence.length() + 1);
    Serial.println(" ====");
    
    // PIERWSZA POŁOWA (45s) - mierzymy przez ~30s w środku
    float temp1_start = temperature;
    
    Serial.println("First half (45s):");
    delay(10000);  // Poczekaj 10s na stabilizację
    
    float temp1_sum = 0;
    for(int i = 0; i < 5; i++) {  // 5 pomiarów co 5s = 25s
      sensors.requestTemperatures();
      delay(5000);
      temperature = sensors.getTempCByIndex(0);
      temp1_sum += temperature;
      Serial.print("  T1[");
      Serial.print(i+1);
      Serial.print("]: ");
      Serial.println(temperature);
    }
    float temp1_avg = temp1_sum / 5;
    
    delay(10000);  // Doczekaj do końca 45s
    
    // DRUGA POŁOWA (45s) - mierzymy przez ~30s w środku  
    Serial.println("Second half (45s):");
    delay(10000);  // Poczekaj 10s na stabilizację
    
    float temp2_sum = 0;
    for(int i = 0; i < 5; i++) {  // 5 pomiarów co 5s = 25s
      sensors.requestTemperatures();
      delay(5000);
      temperature = sensors.getTempCByIndex(0);
      temp2_sum += temperature;
      Serial.print("  T2[");
      Serial.print(i+1);
      Serial.print("]: ");
      Serial.println(temperature);
    }
    float temp2_avg = temp2_sum / 5;
    
    delay(10000);  // Doczekaj do końca 45s
    
    // DEKODOWANIE MANCHESTER:
    // Temp rośnie (T2 > T1) → bit 1
    // Temp spada (T2 < T1) → bit 0
    
    Serial.print("Average T1: ");
    Serial.print(temp1_avg);
    Serial.print(" °C, Average T2: ");
    Serial.print(temp2_avg);
    Serial.println(" °C");
    
    if(temp2_avg > temp1_avg + 0.3) {  // Wzrost = bit 1
      Serial.println("→ Bit 1 detected (temperature RISING ↑)");
      sequence += "1";
    } 
    else if(temp1_avg > temp2_avg + 0.3) {  // Spadek = bit 0
      Serial.println("→ Bit 0 detected (temperature FALLING ↓)");
      sequence += "0";
    }
    else {
      Serial.println("→ No clear transition, assuming 0");
      sequence += "0";
    }
    
    Serial.print("Captured sequence: ");
    Serial.println(sequence);
    
    // Wykryj marker końca "000"
    if(sequence.length() >= 3 && sequence.endsWith("000")) {
      Serial.println("\n=== END MARKER DETECTED (000) ===");
      
      String message = sequence.substring(0, sequence.length() - 3);
      
      Serial.print("Final decoded message: ");
      Serial.println(message);
      Serial.print("Message length: ");
      Serial.print(message.length());
      Serial.println(" bits");
      
      // Reset dla następnej transmisji
      sequence = "";
      started = false;
      
      Serial.println("=== RECEIVER RESET - WAITING FOR NEXT TRANSMISSION ===\n");
    }
    
  } else {
    delay(2000);  // Czekaj na sygnał synchronizacyjny
  }
}
