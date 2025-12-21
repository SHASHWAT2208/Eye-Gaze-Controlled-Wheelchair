#include <ESP8266WiFi.h>

const char *ssid = "Divyank";
const char *password = "12345566";

#define SOUND_VELOCITY 0.034

long duration;
float distanceCm;

WiFiServer server(5005);

const uint8_t PIN_IN1 = D5;
const uint8_t PIN_IN2 = D6;
const uint8_t PIN_ENA = D1;

const uint8_t PIN_IN3 = D7;
const uint8_t PIN_IN4 = D8;
const uint8_t PIN_ENB = D2;

const int ledPin = LED_BUILTIN;

void setupMotorPins()
{
    pinMode(PIN_IN1, OUTPUT);
    pinMode(PIN_IN2, OUTPUT);
    pinMode(PIN_ENA, OUTPUT);

    pinMode(PIN_IN3, OUTPUT);
    pinMode(PIN_IN4, OUTPUT);
    pinMode(PIN_ENB, OUTPUT);

    digitalWrite(PIN_IN1, LOW);
    digitalWrite(PIN_IN2, LOW);
    digitalWrite(PIN_IN3, LOW);
    digitalWrite(PIN_IN4, LOW);
    analogWrite(PIN_ENA, 0);
    analogWrite(PIN_ENB, 0);

    analogWriteFreq(1000);
}

void setup()
{
    Serial.begin(115200);
    delay(10);
    pinMode(ledPin, OUTPUT);
    digitalWrite(ledPin, HIGH);

    setupMotorPins();

    Serial.println();
    Serial.printf("Connecting to %s\n", ssid);
    WiFi.begin(ssid, password);

    int tries = 0;
    while (WiFi.status() != WL_CONNECTED)
    {
        delay(500);
        Serial.print(".");
        tries++;
        if (tries > 60)
        {
            Serial.println("\nFailed to connect. Rebooting...");
            ESP.restart();
        }
    }
    Serial.println();
    Serial.print("Connected. IP: ");
    Serial.println(WiFi.localIP());

    server.begin();
    server.setNoDelay(true);
    Serial.println("Server started on port 5005");
}

String readLineFromClient(WiFiClient &client)
{
    String line = "";
    unsigned long start = millis();
    while (client.connected())
    {
        while (client.available())
        {
            char c = client.read();
            if (c == '\n')
                return line;
            if (c != '\r')
                line += c;
        }
        if (millis() - start > 2000)
            break;
        delay(1);
    }
    return line;
}

void stopAllMotors()
{
    digitalWrite(PIN_IN1, LOW);
    digitalWrite(PIN_IN2, LOW);
    digitalWrite(PIN_IN3, LOW);
    digitalWrite(PIN_IN4, LOW);
    analogWrite(PIN_ENA, 0);
    analogWrite(PIN_ENB, 0);
}

void bothMotorsForward(uint16_t pwm)
{
    digitalWrite(PIN_IN1, HIGH);
    digitalWrite(PIN_IN2, LOW);
    analogWrite(PIN_ENA, pwm);

    digitalWrite(PIN_IN3, HIGH);
    digitalWrite(PIN_IN4, LOW);
    analogWrite(PIN_ENB, pwm);
}

void leftMotorOnly(uint16_t pwm)
{
    digitalWrite(PIN_IN1, HIGH);
    digitalWrite(PIN_IN2, LOW);
    analogWrite(PIN_ENA, pwm);

    digitalWrite(PIN_IN3, LOW);
    digitalWrite(PIN_IN4, LOW);
    analogWrite(PIN_ENB, 0);
}

void rightMotorOnly(uint16_t pwm)
{
    digitalWrite(PIN_IN1, LOW);
    digitalWrite(PIN_IN2, LOW);
    analogWrite(PIN_ENA, 0);
    digitalWrite(PIN_IN3, HIGH);
    digitalWrite(PIN_IN4, LOW);
    analogWrite(PIN_ENB, pwm);
}

uint16_t pwmFromProb(float prob)
{
    if (prob <= 0.0f)
        return 0;
    if (prob > 1.0f)
        prob = 1.0f;
    if (prob < 0.12f)
        return 0;
    float adj = (prob - 0.12f) / (1.0f - 0.12f);
    uint16_t pwm = (uint16_t)(200 + adj * (1023 - 200));
    if (pwm > 1023)
        pwm = 1023;
    return pwm;
}

void loop()
{
    WiFiClient client = server.available();
    if (client)
    {
        Serial.println("Client connected: " + String(client.remoteIP().toString()));
        while (client.connected())
        {
            if (client.available())
            {
                String msg = readLineFromClient(client);
                if (msg.length() == 0)
                    continue;
                Serial.println("Raw Rx: " + msg);
                int comma = msg.indexOf(',');
                if (comma > 0)
                {
                    String label = msg.substring(0, comma);
                    String probStr = msg.substring(comma + 1);
                    label.trim();
                    probStr.trim();
                    float prob = probStr.toFloat();
                    Serial.printf("Parsed: '%s' , prob=%.3f\n", label.c_str(), prob);

                    uint16_t pwm = pwmFromProb(prob);

                    if (label == "Centre")
                    {
                        if (pwm == 0)
                            stopAllMotors();
                        else
                        {
                            bothMotorsForward(pwm);
                            Serial.printf("Centre: Both motors at PWM %u\n", pwm);
                        }
                    }
                    else if (label == "Left")
                    {
                        if (pwm == 0)
                            stopAllMotors();
                        else
                        {
                            leftMotorOnly(pwm);
                            Serial.printf("Left: Left motor at PWM %u\n", pwm);
                        }
                    }
                    else if (label == "Right")
                    {
                        if (pwm == 0)
                            stopAllMotors();
                        else
                        {
                            rightMotorOnly(pwm);
                            Serial.printf("Right: Right motor at PWM %u\n", pwm);
                        }
                    }

                    if (prob > 0.6)
                    {
                        digitalWrite(ledPin, LOW);
                        delay(200);
                        digitalWrite(ledPin, HIGH);
                    }
                    else
                    {
                        digitalWrite(ledPin, LOW);
                        delay(60);
                        digitalWrite(ledPin, HIGH);
                    }
                }
                else
                {
                    Serial.println("Unrecognized format");
                }
                client.println("Done");
            }
            delay(0);
        }
        client.stop();
        Serial.println("Client disconnected");
        stopAllMotors();
    }
    delay(10);
}
