from templates.sql_templates import SQL_TEMPLATES


class TemplateManager:
    def __init__(self):
        self.templates = SQL_TEMPLATES

    def get_template_names(self):
        """获取所有模板名称"""
        return {key: value["name"] for key, value in self.templates.items()}

    def get_template(self, template_key):
        """根据模板键获取模板信息"""
        return self.templates.get(template_key)

    def get_parameters(self, template_key):
        """获取模板的参数列表"""
        template = self.get_template(template_key)
        return template["parameters"] if template else []

    def get_parameter_descriptions(self, template_key):
        """获取参数描述"""
        template = self.get_template(template_key)
        return template["parameter_descriptions"] if template else {}

    def get_base_sql(self, template_key):
        """获取基础SQL模板"""
        template = self.get_template(template_key)
        return template["base_sql"] if template else ""

    def get_values_template(self, template_key):
        """获取VALUES行模板"""
        template = self.get_template(template_key)
        return template["values_template"] if template else ""