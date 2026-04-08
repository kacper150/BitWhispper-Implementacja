#include <DallasTemperature.h>
#include <OneWire.h>

int temp_sensor = 5;
float temperature = 0;
int lowerLimit = 15;
int higherLimit = 32;  
float firstTemp = 0;
float lastTemp = 0;
float previousTemp = 125;

bool started = false;
bool bit0 = true;
String sequence = "";

OneWire oneWirePin(temp_sensor);
DallasTemperature sensors(&oneWirePin);

void setup() {
  Serial.begin(9600);
  sensors.begin();
  Serial.println("BitWhisper Receiver Ready");
}

void loop() {
  sensors.requestTemperatures();
  temperature = sensors.getTempCByIndex(0);
  
  
  Serial.print("Baseline Temperature: ");
  Serial.println(temperature);

  if(temperature > previousTemp && !started) {  
    Serial.println("Thermal signature detected! Starting capture in 3 minutes...");
    started = true;
    delay(150000);  
  }

  previousTemp = temperature;

  if(started) {
    Serial.print("====Checking ");
    Serial.print(sequence.length()+1);
    Serial.println(" bit====");
    bit0 = true;
    float maxTemp = temperature;
    
    for (int i = 0; i < 63; i++) {  
      sensors.requestTemperatures();
      delay(750);
      temperature = sensors.getTempCByIndex(0);

      Serial.print("Baseline Temperature: ");
      Serial.println(temperature);
      
      if(temperature > maxTemp) {
        maxTemp = temperature;
      }
      
      if(i == 0){
        firstTemp = temperature;
      }
      else if(i == 62){
        lastTemp = temperature;
      }
      
       
    }
    
    if(firstTemp>lastTemp) {
      Serial.println("Bit 0 detected (no thermal change)");
      sequence += "0";  
    }
    else{
      Serial.println("Bit 1 detected (temperature is raising)");
      sequence += "1";
    }
    
    Serial.print("Captured sequence: ");
    Serial.println(sequence);
    if(sequence.length() > 3 && sequence.endsWith("000")) {
      Serial.println("=== END MARKER DETECTED ===");
    
      String message = sequence.substring(0, sequence.length() - 3);
      
      Serial.print("Final message: ");
      Serial.println(message);
      
      
      sequence = "";
      started = false;
    }
    

    delay(180000);
  } else {
    delay(2000); 
  }
}