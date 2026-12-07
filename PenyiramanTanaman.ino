/*
 * PROYEK PENYIRAMAN TANAMAN OTOMATIS IoT (ESP32)
 * Sensor Tanah, Sensor Ultrasonik HC-SR04, Relay, Pompa Air
 */

// Library untuk Wi-Fi dan Blynk
#define BLYNK_TEMPLATE_ID "TMPL6p2mqwclB"
#define BLYNK_TEMPLATE_NAME "Penyiraman Tanaman"
#define BLYNK_AUTH_TOKEN "ojp5wHptKDD1XnQ-UrnZ0hPBXwYCeWLz"
#define BLYNK_PRINT Serial


#include <WiFi.h>
#include <WiFiClient.h>
#include <BlynkSimpleEsp32.h>

// Pengaturan WiFi
char ssid[] = "UNM_GUEST";
char pass[] = "#UNMhuman1s";

// Pengaturan Pin
const int RELAY_PIN = 4;      
const int TRIG_PIN = 5;        
const int ECHO_PIN = 18;       
const int SOIL_PIN = 34;       

// Pengaturan Logika Relay
const int POMPA_NYALA = LOW;
const int POMPA_MATI = HIGH;

// Variabel Sensor
int persenTanah = 0;
int jarakAir = 0;
String statusPompa = "MATI";

// Variabel Durasi Menyiram
BlynkTimer timer;
unsigned long waktuMulaiSiram = 0;
const long durasiSiram = 5000;      // Waktu menyiram 5000 milidetik (5 detik)
bool pompaSedangAktif = false;

void setup() {
  Serial.begin(115200);
  
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  digitalWrite(RELAY_PIN, POMPA_MATI); 

  Serial.println("Menghubungkan ke WiFi...");
  Blynk.begin("ojp5wHptKDD1XnQ-UrnZ0hPBXwYCeWLz", "UNM_GUEST", "#UNMhuman1s");

  // Jadwalkan baca sensor setiap 1 detik
  timer.setInterval(1000L, bacaSensor);
}

void bacaSensor() {
  // 1. Baca Sensor Tanah
  int nilaiAnalogTanah = analogRead(SOIL_PIN);
  persenTanah = map(nilaiAnalogTanah, 4095, 1000, 0, 100);
  if (persenTanah < 0) persenTanah = 0;
  if (persenTanah > 100) persenTanah = 100;

  // 2. Baca Jarak Air (tetap dibaca untuk dikirim ke layar HP)
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  long durasiPantulan = pulseIn(ECHO_PIN, HIGH);
  jarakAir = durasiPantulan * 0.034 / 2; 

  // --- 3. LOGIKA ASLI + DURASI ---
  if (persenTanah < 40) {
    // Jika tanah KERING dan pompa belum nyala, nyalakan!
    if (pompaSedangAktif == false) {
      digitalWrite(RELAY_PIN, POMPA_NYALA);
      statusPompa = "MENYALA (Menyiram)";
      pompaSedangAktif = true;
      waktuMulaiSiram = millis(); // Mulai catat waktu
    }
  } else {
    // Jika tanah BASAH (>=40), pastikan pompa mati
    digitalWrite(RELAY_PIN, POMPA_MATI);
    statusPompa = "MATI (Tanah Basah)";
    pompaSedangAktif = false; // Reset status pompa
  }

  // 4. Kirim Data ke Blynk
  Blynk.virtualWrite(V1, persenTanah);
  Blynk.virtualWrite(V2, jarakAir);
  Blynk.virtualWrite(V3, statusPompa);

  // 5. Cetak ke Serial Monitor
  Serial.print("Tanah: "); Serial.print(persenTanah); Serial.print("% | ");
  Serial.print("Jarak Air: "); Serial.print(jarakAir); Serial.print(" cm | ");
  Serial.println(statusPompa);
}

// Fungsi khusus mengecek durasi tanpa menghentikan sistem (tanpa delay)
void cekDurasiPompa() {
  // Jika pompa sedang menyala DAN waktu yang berlalu sudah mencapai 5 detik
  if (pompaSedangAktif == true && (millis() - waktuMulaiSiram >= durasiSiram)) {
    digitalWrite(RELAY_PIN, POMPA_MATI);       // Matikan pompa
    statusPompa = "MATI (Jeda Meresap)";       // Ubah tulisan status
    Blynk.virtualWrite(V3, statusPompa);       // Kirim ke HP
    
    pompaSedangAktif = false; // Reset, agar logika tanah bisa mengecek kembali
  }
}

void loop() {
  Blynk.run();         
  timer.run();         
  cekDurasiPompa();  // Selalu pantau durasi 5 detiknya di sini  
}
