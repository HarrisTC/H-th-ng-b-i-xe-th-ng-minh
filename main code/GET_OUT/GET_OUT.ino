#include <SPI.h>
#include <MFRC522.h>
 #include <Servo.h>
#define SS_PIN 10
#define RST_PIN 9
MFRC522 rfid(SS_PIN, RST_PIN);   // Create MFRC522 instance.
 Servo myservo;  // create servo object to control a servo
// twelve servo objects can be created on most boards
byte nuidPICC[4];
int pos = 0;    // variable to store the servo position
int flag_open = 0;   // check ir open status
int flag_close = 0;  // check ir close status 
void setup() 
{
  Serial.begin(9600);   // Initiate a serial communication
  SPI.begin();      // Initiate  SPI bus
  myservo.attach(6);
  myservo.write(90);
  rfid.PCD_Init();   // Initiate rfid
  pinMode(A0, INPUT);  // Set the IR sensor pin as input
}
void loop() 
{
  // SENSOR
  int x_open = digitalRead(A0); // Read the state from the IR sensor
  if(x_open==0 && flag_open==0){
    Serial.println("NEW CAR IS READY.");
    delay(500);
  }

  // INOUT
  String data = "";
  while(Serial.available() > 0){
    char c = Serial.read();
    data = data + c;
    delay(2);
  }
  data.trim();
  if(data != ""){
    if(data == "O"){
      for (int pos = 90; pos >= 0; pos -= 1) {
      myservo.write(pos);
      delay(20);
    }
      flag_open = 1;
      delay(200);
    }
    data = "";
  }
   if(x_open==1 && flag_open==1){
    flag_open = 0;
    delay(800);
    
    for (pos = 0; pos <= 90; pos += 1) { // goes from 0 degrees to 180 degrees
        // in steps of 1 degree
        myservo.write(pos);              // tell servo to go to position in variable 'pos'
        delay(20);                       // waits 15ms for the servo to reach the position
      }
    Serial.println("NEW CAR GOT INSIDE.");
    //slot++;
  }
  
  // Look for new cards
  if ( ! rfid.PICC_IsNewCardPresent()) 
  {
    return;
  }
  // Select one of the cards
  if ( ! rfid.PICC_ReadCardSerial()) 
  {
    return;
  }
  //Show UID on serial monitor
  
  if (rfid.uid.uidByte[0] != nuidPICC[0] || 
    rfid.uid.uidByte[1] != nuidPICC[1] || 
    rfid.uid.uidByte[2] != nuidPICC[2] || 
    rfid.uid.uidByte[3] != nuidPICC[3] ) {
    // Store NUID into nuidPICC array
    for (byte i = 0; i < 4; i++) {
      nuidPICC[i] = rfid.uid.uidByte[i];
    }
   
    Serial.print("UID out :");
    printHex(rfid.uid.uidByte, rfid.uid.size);
    Serial.println();
  }
  
} 
void printHex(byte *buffer, byte bufferSize) {
  for (byte i = 0; i < bufferSize; i++) {
    Serial.print(buffer[i] < 0x10 ? " 0" : " ");
    Serial.print(buffer[i], HEX);
  }
}