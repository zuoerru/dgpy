from django.test import TestCase
from django.urls import reverse
import json

class CisaTests(TestCase):
    
    def test_index_view(self):
        """测试CISA首页视图是否正常工作"""
        response = self.client.get(reverse('cisa:index'))
        self.assertEqual(response.status_code, 200)
        
    def test_get_data_api(self):
        """测试获取CISA数据API"""
        response = self.client.get(reverse('cisa:get_data'))
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue('success' in data)
        
    def test_update_logs_api(self):
        """测试获取更新日志API"""
        response = self.client.get(reverse('cisa:get_update_logs'))
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue('success' in data)
