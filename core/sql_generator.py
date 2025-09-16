from core.template_manager import TemplateManager


class SQLGenerator:
    def __init__(self):
        self.template_manager = TemplateManager()

    def generate_sql(self, template_key, parameter_data):
        """
        生成完整的SQL语句

        Args:
            template_key: 模板键
            parameter_data: 参数数据列表，每个元素是一个字典

        Returns:
            生成的SQL语句
        """
        if not parameter_data:
            return ""

        base_sql = self.template_manager.get_base_sql(template_key)
        values_template = self.template_manager.get_values_template(template_key)

        if not base_sql or not values_template:
            return ""

        values_rows = []
        for params in parameter_data:
            if self._validate_parameters(template_key, params):
                values_row = self._fill_template(values_template, params)
                values_rows.append(values_row)

        if not values_rows:
            return ""

        values_sql = ',\n'.join(values_rows)
        return base_sql.replace('{values_rows}', values_sql)

    def _fill_template(self, template, params):
        """填充模板"""
        result = template
        for key, value in params.items():
            placeholder = '{' + key + '}'
            result = result.replace(placeholder, str(value))
        return result

    def _validate_parameters(self, template_key, params):
        """验证参数是否完整"""
        required_params = self.template_manager.get_parameters(template_key)
        for param in required_params:
            if param not in params or not str(params[param]).strip():
                return False
        return True

    def get_parameters_for_template(self, template_key):
        """获取模板所需的参数列表"""
        return self.template_manager.get_parameters(template_key)

    def get_parameter_descriptions(self, template_key):
        """获取参数描述"""
        return self.template_manager.get_parameter_descriptions(template_key)