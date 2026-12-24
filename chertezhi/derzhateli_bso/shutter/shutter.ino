// Шторка второго луча. ESP32-C3 SuperMini + серво MG90S на 180 градусов + кнопка.
// Нажал: пауза, луч 2 открыт, луч 2 закрыт. Нажал ещё раз во время паузы: отмена.
// Плата не управляет лазером и высоким напряжением и ничего не знает о них.
//
// Arduino IDE: плата "ESP32C3 Dev Module", USB CDC On Boot: Enabled, ядро esp32 версии 3.x
//
// Провода:
//   серво оранжевый (сигнал) -> GPIO3
//   серво красный (плюс)     -> 5V
//   серво коричневый (минус) -> G
//   кнопка                   -> GPIO1 и G
//   конденсатор 470 мкФ 10 В -> между 5V и G, полоска (минус) к G

// ---- Эти числа можно менять ----
const uint32_t PAUSE_MS  = 4000;   // пауза после нажатия: стол успокаивается
const uint32_t OPEN_MS   = 1000;   // сколько открыт луч 2
const int      CLOSED_US = 1100;   // серво внизу, шторка закрыта
const int      OPEN_US   = 1700;   // серво вверху. Рычажок идёт вниз, а не вверх? Поменяй: CLOSED_US 1900, OPEN_US 1300

// ---- Дальше менять не нужно ----
const uint8_t  SERVO_PIN  = 3;
const uint8_t  BUTTON_PIN = 1;
const uint32_t MOVE_MS    = 400;   // плавный ход, чтобы не трясти стол
const uint32_t LATE_MS    = 250;   // серво догоняет последний импульс
const uint32_t PERIOD_US  = 20000; // 50 раз в секунду
const uint8_t  BITS       = 14;

int nowUs = CLOSED_US;

void pulse(int us) {
  us = constrain(us, 900, 2100);
  nowUs = us;
  ledcWrite(SERVO_PIN, (uint32_t)us * (1UL << BITS) / PERIOD_US);
}

// Без импульсов серво молчит и не дрожит, а шестерёнки держат рычажок.
void rest() { ledcWrite(SERVO_PIN, 0); }

void moveTo(int target) {
  const int from = nowUs;
  const uint32_t start = millis();
  uint32_t t;
  while ((t = millis() - start) < MOVE_MS) {
    pulse(from + (int)((long)(target - from) * (long)t / (long)MOVE_MS));
    delay(10);
  }
  pulse(target);
  delay(LATE_MS);
  rest();
}

// true один раз на каждое нажатие. Кнопка, зажатая при включении, не считается.
bool pressed() {
  static bool stable = true, last = true, armed = false;
  static uint32_t changed = 0;
  const bool down = digitalRead(BUTTON_PIN) == LOW;
  if (down != last) { last = down; changed = millis(); }
  if (millis() - changed < 30 || down == stable) return false;
  stable = down;
  if (!down) { armed = true; return false; }
  if (!armed) return false;
  armed = false;
  return true;
}

void setup() {
  Serial.begin(115200);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  if (!ledcAttach(SERVO_PIN, 1000000UL / PERIOD_US, BITS)) {
    Serial.println("Ошибка: нет сигнала на серво");
  }
  // После любого включения или сбоя сначала закрыть.
  pulse(CLOSED_US);
  delay(800);
  rest();
  enableLoopWDT();   // программа зависла: плата перезапустится и закроет шторку
  Serial.println("Готово. Шторка закрыта.");
}

void loop() {
  enum State { CLOSED, WAITING, OPENED };
  static State state = CLOSED;
  static uint32_t since = 0;

  const bool hit = pressed();

  switch (state) {
    case CLOSED:
      if (hit) { state = WAITING; since = millis(); Serial.println("Пауза, стол не трогай"); }
      break;
    case WAITING:
      if (hit) { state = CLOSED; Serial.println("Отмена"); }
      else if (millis() - since >= PAUSE_MS) {
        moveTo(OPEN_US);
        state = OPENED; since = millis();
        Serial.println("Луч 2 открыт");
      }
      break;
    case OPENED:
      if (hit || millis() - since >= OPEN_MS) {
        moveTo(CLOSED_US);
        state = CLOSED;
        Serial.println("Луч 2 закрыт. Осталось пятно? Это память.");
      }
      break;
  }
  delay(2);
}
