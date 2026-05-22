// ===============================
// === Pin Configuration ===
// ===============================

// --- Motor A (Left Motor) ---
#define RPWM_A 9
#define LPWM_A 10
#define REN_A 11
#define LEN_A 12

// --- Motor B (Right Motor) ---
#define RPWM_B 5
#define LPWM_B 6
#define REN_B 7
#define LEN_B 8

// --- Bluetooth Module ---
#define BT_RX 4
#define BT_TX 13

// --- Relay & IR Sensor ---
const int relayPin = A0;
const int irSensorPin = A1;

// ===============================
// === Libraries & Objects ===
#include <SoftwareSerial.h>
#include <SHT21.h>
#include <MPU6050.h>
#include <Wire.h>

SoftwareSerial bluetooth(BT_RX, BT_TX);
SHT21 sht21;
MPU6050 mpu;

int speedVal = 100;       // Motor speed
char lastCommand = 'S';   // stores last command received
bool motorActive = false; // tracks if robot is currently moving

// ===============================
// === Setup ===
void setup()
{
    Serial.begin(9600);
    bluetooth.begin(9600);
    Wire.begin();

    // Motor pins
    pinMode(RPWM_A, OUTPUT);
    pinMode(LPWM_A, OUTPUT);
    pinMode(REN_A, OUTPUT);
    pinMode(LEN_A, OUTPUT);
    pinMode(RPWM_B, OUTPUT);
    pinMode(LPWM_B, OUTPUT);
    pinMode(REN_B, OUTPUT);
    pinMode(LEN_B, OUTPUT);

    // Relay & IR
    pinMode(relayPin, OUTPUT);
    pinMode(irSensorPin, INPUT);
    digitalWrite(relayPin, LOW);

    stopMotors();

    // Initialize MPU6050
    mpu.initialize();
    if (!mpu.testConnection())
    {
        Serial.println("MPU6050 connection failed!");
        while (1)
            ;
    }

    Serial.println("Robot Ready");
    bluetooth.println("Robot Ready");
}

// ===============================
// === Loop ===
void loop()
{
    // --- Handle Bluetooth Commands ---
    if (bluetooth.available())
    {
        char c = bluetooth.read();
        //    jSerial.println(c);

        if (c == 'F' || c == 'B' || c == 'L' || c == 'R')
        {
            if (c == lastCommand && motorActive)
            {
                stopMotors();
                motorActive = false;
                //        Serial.println("Released → STOP");
                //        bluetooth.println("Released → STOP");
            }
            else
            {
                if (c == 'F')
                    forward();
                else if (c == 'B')
                    backward();
                else if (c == 'L')
                    left();
                else if (c == 'R')
                    right();
                motorActive = true;
            }
            lastCommand = c;
        }

        if (c == 'r')
            digitalWrite(relayPin, HIGH);
        else if (c == 'g')
            digitalWrite(relayPin, LOW);
    }

    // --- Read Sensors ---
    int irVal = digitalRead(irSensorPin);
    float temp = sht21.getTemperature();
    float hum = sht21.getHumidity();

    int16_t ax, ay, az, gx, gy, gz;
    mpu.getMotion6(&ax, &ay, &az, &gx, &gy, &gz);
    float Ax = ax / 16384.0;
    float Ay = ay / 16384.0;
    float Az = az / 16384.0;
    float Gx = gx / 131.0;
    float Gy = gy / 131.0;
    float Gz = gz / 131.0;

    // Calculate Pitch and Roll (degrees)
    float pitch = atan2(Ay, sqrt(Ax * Ax + Az * Az)) * 180.0 / PI;
    float roll = atan2(-Ax, Az) * 180.0 / PI;

    // Send all readings via Serial to Python
    Serial.print("IR:");
    Serial.print(irVal);
    Serial.print(",Temp:");
    Serial.print(temp, 2);
    Serial.print(",Hum:");
    Serial.print(hum, 2);
    Serial.print(",Ax:");
    Serial.print(Ax, 2);
    Serial.print(",Ay:");
    Serial.print(Ay, 2);
    Serial.print(",Az:");
    Serial.print(Az, 2);
    Serial.print(",Gx:");
    Serial.print(Gx, 2);
    Serial.print(",Gy:");
    Serial.print(Gy, 2);
    Serial.print(",Gz:");
    Serial.print(Gz, 2);
    Serial.print(",Pitch:");
    Serial.print(pitch, 2);
    Serial.print(",Roll:");
    Serial.println(roll, 2);

    delay(200); // Update every 200 ms
}

// ===============================
// === Motor Functions ===
void forward()
{
    digitalWrite(REN_A, HIGH);
    digitalWrite(LEN_A, HIGH);
    digitalWrite(REN_B, HIGH);
    digitalWrite(LEN_B, HIGH);
    analogWrite(RPWM_A, speedVal);
    analogWrite(LPWM_A, 0);
    analogWrite(RPWM_B, 0);
    analogWrite(LPWM_B, speedVal);
    //  bluetooth.println("Forward");
}

void backward()
{
    digitalWrite(REN_A, HIGH);
    digitalWrite(LEN_A, HIGH);
    digitalWrite(REN_B, HIGH);
    digitalWrite(LEN_B, HIGH);
    analogWrite(RPWM_A, 0);
    analogWrite(LPWM_A, speedVal);
    analogWrite(RPWM_B, speedVal);
    analogWrite(LPWM_B, 0);
    //  bluetooth.println("Backward");
}

void right()
{
    digitalWrite(REN_A, HIGH);
    digitalWrite(LEN_A, HIGH);
    digitalWrite(REN_B, HIGH);
    digitalWrite(LEN_B, HIGH);
    analogWrite(RPWM_A, speedVal);
    analogWrite(LPWM_A, 0);
    analogWrite(RPWM_B, speedVal);
    analogWrite(LPWM_B, 0);
    //  bluetooth.println("Right");
}

void left()
{
    digitalWrite(REN_A, HIGH);
    digitalWrite(LEN_A, HIGH);
    digitalWrite(REN_B, HIGH);
    digitalWrite(LEN_B, HIGH);
    analogWrite(RPWM_A, 0);
    analogWrite(LPWM_A, speedVal);
    analogWrite(RPWM_B, 0);
    analogWrite(LPWM_B, speedVal);
    //  bluetooth.println("Left");
}

void stopMotors()
{
    digitalWrite(REN_A, LOW);
    digitalWrite(LEN_A, LOW);
    digitalWrite(REN_B, LOW);
    digitalWrite(LEN_B, LOW);
    analogWrite(RPWM_A, 0);
    analogWrite(LPWM_A, 0);
    analogWrite(RPWM_B, 0);
    analogWrite(LPWM_B, 0);
    //  bluetooth.println("Stop");
}