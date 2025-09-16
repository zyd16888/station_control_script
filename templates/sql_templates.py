SQL_TEMPLATES = {
    "mqttinfo": {
        "name": "MQTT信息表插入(mqttinfo)",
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
        "name": "充电站表插入(chargingstation)",
        "base_sql": """INSERT INTO chargingstation (ChargingStationID, ChargingStationName, BranchCompanyID, GPSLongitude, GPSLatitude, ChargingstationAddress, ChargingstationImage, ProvinceId, CityId, AreaCode, StationCapacity, StationFlag, EquipmentCount, CompanyNo, Enabled, CreateUser, CreateDTTM, UpdateUser, UpdateDTTM, IdCode)
VALUES
{values_rows}""",
        "values_template": "('{ChargingStationID}', '{ChargingStationName}', NULL, 0.000000, 0.000000, '{ChargingstationAddress}', '/tmp/img/station.png', '11000', '110000', '110112', 1440, '{StationFlag}', {EquipmentCount}, 'LRSY', 1, 'ck', '2016-09-12 11:03:39', 'ck', '2016-09-12 11:03:37', '{IdCode}')",
        "parameters": [
            "ChargingStationID",
            "ChargingStationName",
            "ChargingstationAddress",
            "StationFlag",
            "EquipmentCount",
            "IdCode",
        ],
        "parameter_descriptions": {
            "ChargingStationID": "场站ID编号，由运维提供",
            "ChargingStationName": "场站名称，由运维提供",
            "ChargingstationAddress": "场站地址，由运维提供",
            "StationFlag": "随机字符串，由运维提供",
            "EquipmentCount": "设备数量，由运维提供",
            "IdCode": "身份识别码，由隆瑞提供",
        },
    },
    "equipment": {
        "name": "设备表插入(equipment)",
        "base_sql": """INSERT INTO equipment (EquipmentID, EquipmentName, EquipmentNo, EQuipmentCode, EquipmentAdd, ChargingStationID, ChargingStationName, GPSLongitude, GPSLatitude, Manufacturer, EquipmentType, EquipmentPowerType, CurrentType, Power, DateTime, AgreementID, Active, EquipmentIP, JrEquipmentNo, EquipmentPort, DeleteFlag, CreateUser, CreateDTTM, UpdateUser, UpdateDTTM, GunCount)
VALUES
{values_rows}""",
        "values_template": "('{EquipmentID}', '{EquipmentName}', '{EquipmentNo}', '{EQuipmentCode}', '{EquipmentAdd}', '{ChargingStationID}', '{ChargingStationName}', 0.000000, 0.000000, '华商三优', '{EquipmentType}', '1', '{CurrentType}', '{Power}', '{DateTime}', '{AgreementID}', 1, '{EquipmentIP}', '{JrEquipmentNo}', '{EquipmentPort}', 0, 'hssy', '2016-09-19 14:26:59', 'hssy', '2025-05-27 16:10:14', '2')",
        "parameters": [
            "EquipmentID",
            "EquipmentName",
            "EquipmentNo",
            "EQuipmentCode",
            "EquipmentAdd",
            "ChargingStationID",
            "ChargingStationName",
            "EquipmentType",
            "CurrentType",
            "Power",
            "DateTime",
            "AgreementID",
            "EquipmentIP",
            "JrEquipmentNo",
            "EquipmentPort",
        ],
        "parameter_descriptions": {
            "EquipmentID": "随机字符串不重复即可，运维提供",
            "EquipmentName": "充电桩样式固定顺序递增或者找隆瑞提供",
            "EquipmentNo": "设备编号样式固定自增或找隆瑞提供",
            "EQuipmentCode": "充电桩上面的设备编号，施工方提供或者空着不填也行",
            "EquipmentAdd": "手动更新，场站地址，运维提供",
            "ChargingStationID": "手动更新，场站ID编号，运维提供",
            "ChargingStationName": "手动更新，场站名称，运维提供",
            "EquipmentType": "复兴版充电桩写10，其他类型写9",
            "CurrentType": "交流或直流",
            "Power": "充电桩功率，格式150KW",
            "DateTime": "日期格式2025-05-27",
            "AgreementID": "复兴版充电桩写10，其他类型写9",
            "EquipmentIP": "充电桩IP",
            "JrEquipmentNo": "加燃设备编号",
            "EquipmentPort": "充电桩端口",
        },
    },
}
