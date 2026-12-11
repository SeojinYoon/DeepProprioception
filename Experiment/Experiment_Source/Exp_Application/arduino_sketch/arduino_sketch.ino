
#define START_TRIGGER 13
#define STOP_TRIGGER 11

#define LASER 4


char character;
char buffer[20];

// Laser mode, light mode 두개로 나눠서 짜야함

void setup() {
  // Serial communication
  Serial.begin(9600);
  Serial.println("Serial Port connected!!!");

  // put your setup code here, to run once:
  pinMode(START_TRIGGER, OUTPUT);
  pinMode(STOP_TRIGGER, OUTPUT);
  
  pinMode(LASER, OUTPUT);

  digitalWrite(START_TRIGGER, LOW);
  digitalWrite(STOP_TRIGGER, LOW);
  
}

void loop() {
  if (Serial.available()) {
    // read the incoming byte
    character = Serial.read();
    
    sprintf(buffer, "%c", character);
    Serial.print(buffer);
    
    if (character == 'r') {
      Serial.println("Exp Ready");
      }
    else if (character == 's') {
      Serial.println("Exp Start");
      
      // Triggering start
      digitalWrite(START_TRIGGER, HIGH);
      digitalWrite(LASER, HIGH);
      delay(1000);

      digitalWrite(START_TRIGGER, LOW);
      delay(5000); // 5000
      
      digitalWrite(LASER, LOW);
      }
    else if (character == 'z') {
      Serial.println("Exp Stop");
      
      // Triggering stop
      digitalWrite(STOP_TRIGGER, HIGH);
      digitalWrite(LASER, HIGH);
      delay(1000);

      digitalWrite(STOP_TRIGGER, LOW);
      delay(5000); // 5000
  
      digitalWrite(LASER, LOW);    
      }
    else if (character == 't') {
      // testing laser
      
      Serial.println("Test");

      digitalWrite(LASER, HIGH);
      delay(10000); // 5000
 
      digitalWrite(LASER, LOW);
      
    }
  }
}
