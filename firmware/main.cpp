#include <Arduino.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <OneWire.h>
#include <DallasTemperature.h>

// --- Broches ---
#define SSR_PIN       9
#define ALARM_PIN     8
#define DS18B20_PIN   2
#define POT_PIN       A0   // simule PT100 dans Wokwi

// --- Seuils ---
#define T_ALARM      75.0
#define T_MAX_ABS    80.0

// --- PID validés Jupyter ---
float Kp = 2.0;
float Ki = 0.05;
float Kd = 15.0;
float T_consigne = 50.0;

// --- Objets ---
LiquidCrystal_I2C lcd(0x27, 16, 2);
OneWire oneWire(DS18B20_PIN);
DallasTemperature ds18b20(&oneWire);

// --- Variables PID ---
float integral  = 0.0;
float prev_err  = 0.0;
float T_pt100   = 20.0;
float T_ds18b20 = 20.0;
float commande  = 0.0;
unsigned long lastTime = 0;
bool alarme_active = false;

void setup() {
  Serial.begin(9600);
  Wire.begin();
  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("P6 Temp Control");
  lcd.setCursor(0, 1);
  lcd.print("Demarrage PID..");
  delay(2000);
  lcd.clear();
  ds18b20.begin();
  pinMode(SSR_PIN,   OUTPUT);
  pinMode(ALARM_PIN, OUTPUT);
  analogWrite(SSR_PIN, 0);
  Serial.println("timestamp_ms,T_pt100,T_ds18b20,consigne,pwm,alarme");
}

void loop() {
  if (millis() - lastTime < 1000) return;
  lastTime = millis();

  // Simuler PT100 avec potentiomètre (0-1023 → 20-80°C)
  int pot = analogRead(POT_PIN);
  T_pt100 = map(pot, 0, 1023, 200, 800) / 10.0;

  // DS18B20
  ds18b20.requestTemperatures();
  float raw = ds18b20.getTempCByIndex(0);
  T_ds18b20 = (raw == -127.0) ? T_pt100 : raw;

  // Alarme
  if (T_pt100 >= T_ALARM) {
    alarme_active = true;
    analogWrite(SSR_PIN, 0);
    digitalWrite(ALARM_PIN, HIGH);
    integral = 0;
  } else {
    alarme_active = false;
    digitalWrite(ALARM_PIN, LOW);
    float err  = T_consigne - T_pt100;
    integral  += err;
    integral   = constrain(integral, -500, 500);
    float deriv = err - prev_err;
    commande    = Kp*err + Ki*integral + Kd*deriv;
    commande    = constrain(commande, 0, 100);
    prev_err    = err;
    analogWrite(SSR_PIN, (int)(commande * 2.55));
  }

  // LCD
  lcd.setCursor(0, 0);
  lcd.print("T:");
  lcd.print(T_pt100, 1);
  lcd.print("C S:");
  lcd.print(T_consigne, 0);
  lcd.print("C  ");
  lcd.setCursor(0, 1);
  if (alarme_active) {
    lcd.print("!! ALARME 75C !!");
  } else {
    lcd.print("PWM:");
    lcd.print((int)commande);
    lcd.print("% V:");
    lcd.print(T_ds18b20, 1);
    lcd.print("C  ");
  }

  // CSV série
  Serial.print(millis()); Serial.print(",");
  Serial.print(T_pt100, 2); Serial.print(",");
  Serial.print(T_ds18b20, 2); Serial.print(",");
  Serial.print(T_consigne, 1); Serial.print(",");
  Serial.print((int)commande); Serial.print(",");
  Serial.println(alarme_active ? 1 : 0);
}