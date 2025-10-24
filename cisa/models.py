from django.db import models
from django.utils import timezone

class CISA(models.Model):
    # 根据CSV文件的格式定义字段
    cve_id = models.CharField(max_length=50, verbose_name='CVE编号', null=True, blank=True)
    vendor_project = models.CharField(max_length=200, verbose_name='供应商/项目', null=True, blank=True)
    product = models.CharField(max_length=200, verbose_name='产品', null=True, blank=True)
    vulnerability_name = models.CharField(max_length=500, verbose_name='漏洞名称', null=True, blank=True)
    date_added = models.DateField(verbose_name='添加日期', null=True, blank=True)
    short_description = models.TextField(verbose_name='简要描述', null=True, blank=True)
    required_action = models.TextField(verbose_name='所需操作', null=True, blank=True)
    due_date = models.DateField(verbose_name='截止日期', null=True, blank=True)
    known_ransomware_campaign_use = models.CharField(max_length=10, verbose_name='已知勒索软件使用', null=True, blank=True)
    notes = models.TextField(verbose_name='备注', null=True, blank=True)
    
    # 额外字段
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = 'CISA漏洞信息'
        verbose_name_plural = 'CISA漏洞信息'
        ordering = ['-date_added']
    
    def __str__(self):
        return f'{self.cve_id or "未知"} - {self.vulnerability_name[:50] or "未知漏洞"}'

class CISALog(models.Model):
    # 更新日志模型
    update_type = models.CharField(max_length=20, verbose_name='更新类型', choices=[
        ('auto', '自动更新'),
        ('manual', '手动更新')
    ])
    update_time = models.DateTimeField(auto_now_add=True, verbose_name='更新时间')
    file_name = models.CharField(max_length=100, verbose_name='文件名', null=True, blank=True)
    start_date = models.DateField(verbose_name='开始日期', null=True, blank=True)
    end_date = models.DateField(verbose_name='结束日期', null=True, blank=True)
    total_records = models.IntegerField(verbose_name='总记录数', default=0)
    new_records = models.IntegerField(verbose_name='新增记录数', default=0)
    status = models.CharField(max_length=20, verbose_name='状态', choices=[
        ('success', '成功'),
        ('failed', '失败')
    ], default='success')
    error_message = models.TextField(verbose_name='错误信息', null=True, blank=True)
    
    class Meta:
        verbose_name = 'CISA更新日志'
        verbose_name_plural = 'CISA更新日志'
        ordering = ['-update_time']
    
    def __str__(self):
        return f'{self.get_update_type_display()} - {self.update_time.strftime("%Y-%m-%d %H:%M:%S")}'
