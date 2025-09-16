SQL_TEMPLATES = {
    "mqttinfo": {
        "name": "MQTT信息表插入",
        "base_sql": """INSERT INTO mqttinfo (ID, MqttHost, MqttClientID, MqttUserName, MqttPassword, MqttTopic, StationNo, CaFilePath, ClientCrtFilePath, ClientKeyFilePath, key, MqttTopicSend, MqttTopicReceive)
VALUES
{values_rows}""",
        "values_template": "({ID}, 'ssl://223.71.125.242:18883', '{MqttClientID}', NULL, NULL, '{MqttTopic}', NULL, '/home/certs/cacert.pem', '/home/certs/client-cert.pem', '/home/certs/client-key.pem', NULL, NULL, NULL)",
        "parameters": ["ID", "MqttClientID", "MqttTopic"],
        "parameter_descriptions": {
            "ID": "ID编号",
            "MqttClientID": "MQTT客户端ID，通常与场站ID相同",
            "MqttTopic": "MQTT主题，具体同场站ID即可，运维提供",
        },
    },
    "chargingstation": {
        "name": "充电站表插入",
        "base_sql": """INSERT INTO chargingstation (ChargingStationID, ChargingStationName, BranchCompanyID, GPSLongitude, GPSLatitude, ChargingstationAddress, ChargingstationImage, ProvinceId, CityId, AreaCode, StationCapacity, StationFlag, EquipmentCount, CompanyNo, Enabled, CreateUser, CreateDTTM, UpdateUser, UpdateDTTM, IdCode)
VALUES
{values_rows}""",
        "values_template": "('{station_id}', '{station_name}', NULL, 0.000000, 0.000000, '{station_address}', '/tmp/img/station.png', '11000', '110000', '110112', 1440, '{station_flag}', {equipment_count}, 'LRSY', 1, 'ck', '2016-09-12 11:03:39', 'ck', '2016-09-12 11:03:37', '{id_code}')",
        "parameters": [
            "station_id",
            "station_name",
            "station_address",
            "station_flag",
            "equipment_count",
            "id_code",
        ],
        "parameter_descriptions": {
            "station_id": "场站ID编号，由运维提供",
            "station_name": "场站名称，由运维提供",
            "station_address": "场站地址，由运维提供",
            "station_flag": "随机字符串，由运维提供",
            "equipment_count": "设备数量，由运维提供",
            "id_code": "身份识别码，由隆瑞提供",
        },
    },
    "equipment": {
        "name": "设备表插入",
        "base_sql": """INSERT INTO equipment (EquipmentID, EquipmentName, EquipmentNo, EQuipmentCode, EquipmentAdd, ChargingStationID, ChargingStationName, GPSLongitude, GPSLatitude, Manufacturer, EquipmentType, EquipmentPowerType, CurrentType, Power, DateTime, AgreementID, Active, EquipmentIP, JrEquipmentNo, EquipmentPort, DeleteFlag, CreateUser, CreateDTTM, UpdateUser, UpdateDTTM, GunCount)
VALUES
{values_rows}""",
        "values_template": "('{equipment_id}', '{equipment_name}', '{equipment_no}', '{equipment_code}', '{station_address}', '{station_id}', '{station_name}', 0.000000, 0.000000, '华商三优', '{equipment_type}', '1', '{current_type}', '{power}', '{date_time}', '{agreement_id}', 1, '{equipment_ip}', '{jr_equipment_no}', '{equipment_port}', 0, 'hssy', '2016-09-19 14:26:59', 'hssy', '2025-05-27 16:10:14', '2')",
        "parameters": [
            "equipment_id",
            "equipment_name",
            "equipment_no",
            "equipment_code",
            "station_address",
            "station_id",
            "station_name",
            "equipment_type",
            "current_type",
            "power",
            "date_time",
            "agreement_id",
            "equipment_ip",
            "jr_equipment_no",
            "equipment_port",
        ],
        "parameter_descriptions": {
            "equipment_id": "设备ID",
            "equipment_name": "设备名称",
            "equipment_no": "设备编号",
            "equipment_code": "设备代码",
            "station_address": "场站地址",
            "station_id": "场站ID",
            "station_name": "场站名称",
            "equipment_type": "复兴版充电桩写10，其他类型写9",
            "current_type": "交流或直流",
            "power": "充电桩功率，格式如150KW",
            "date_time": "日期格式，如2025-05-27",
            "agreement_id": "协议ID",
            "equipment_ip": "设备IP地址",
            "jr_equipment_no": "Jr设备编号",
            "equipment_port": "设备端口",
        },
    },
}
