# Объединение клиентов CRM + 1C (Тестовое задание)

Сервис для дедупликации и транзитивного объединения клиентских записей из CRM и 1С:ERP.

## Запуск
`ash
python main.py
`
Сервис слушает порт $PORT (или 8080) и отдаёт объединённый JSON по эндпоинтам /, /result и /result.json.

## Результат
- JSON файл доступен напрямую в репозитории: 
esult.json
- Публичный эндпоинт (GitHub Raw): [https://raw.githubusercontent.com/ClipFailer/crm-erp-client-merge/main/result.json](https://raw.githubusercontent.com/ClipFailer/crm-erp-client-merge/main/result.json)
- GitHub Pages: [https://clipfailer.github.io/crm-erp-client-merge/result.json](https://clipfailer.github.io/crm-erp-client-merge/result.json)

## Статистика объединения
- crm_fetched: 17
- erp_fetched: 11
- 
ecords_dropped: 5 (спам со status: spam и пустые/невалидные контакты)
- duplicates_merged: 7
- unique_clients: 16

## Служебные контакты-ловушки
- +74951234567: общий корпоративный телефон сотрудников A, B, C, D (разные люди с индивидуальными рабочими email).
- info@bestcompany.ru: общая входящая корпоративная почта разных клиентов-гостей (Гость 1, 2, 3 с уникальными номерами).
