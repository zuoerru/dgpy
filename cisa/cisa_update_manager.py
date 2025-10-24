import os
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime, timedelta
import logging
from django.conf import settings
from .models import CISA, CISALog

# 配置日志
logger = logging.getLogger(__name__)

class CISAUpdateManager:
    def __init__(self):
        self.base_url = 'https://www.cisa.gov/known-exploited-vulnerabilities-catalog'
        self.download_dir = os.path.join(settings.BASE_DIR, 'cisa_data')
        os.makedirs(self.download_dir, exist_ok=True)
    
    def get_csv_download_url(self):
        """从CISA网页获取CSV下载链接"""
        try:
            response = requests.get(self.base_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            # 查找CSV下载按钮
            csv_button = soup.find('a', string=lambda text: text and 'CSV' in text)
            if csv_button and csv_button.get('href'):
                csv_url = csv_button['href']
                if not csv_url.startswith('http'):
                    csv_url = 'https://www.cisa.gov' + csv_url
                return csv_url
            return None
        except Exception as e:
            logger.error(f'获取CSV下载链接失败: {e}')
            return None
    
    def download_csv(self):
        """下载CSV文件"""
        try:
            csv_url = self.get_csv_download_url()
            if not csv_url:
                raise Exception('无法获取CSV下载链接')
            
            # 生成文件名
            today = datetime.now().strftime('%Y%m%d')
            filename = f'cisa-{today}.csv'
            filepath = os.path.join(self.download_dir, filename)
            
            # 下载文件
            response = requests.get(csv_url, timeout=60)
            response.raise_for_status()
            
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            logger.info(f'CSV文件下载成功: {filename}')
            return filepath, filename
        except Exception as e:
            logger.error(f'下载CSV文件失败: {e}')
            raise
    
    def compare_with_previous(self, current_file):
        """与前一天的CSV文件进行比较，找出新增行"""
        try:
            # 获取当前文件日期
            current_date = datetime.now()
            
            # 查找前一天的文件
            yesterday = (current_date - timedelta(days=1)).strftime('%Y%m%d')
            previous_file = os.path.join(self.download_dir, f'cisa-{yesterday}.csv')
            
            # 读取当前文件
            current_df = pd.read_csv(current_file)
            
            # 如果存在前一天的文件，则进行比较
            if os.path.exists(previous_file):
                previous_df = pd.read_csv(previous_file)
                
                # 根据CVE ID或漏洞名称进行比较
                if 'cveID' in current_df.columns and 'cveID' in previous_df.columns:
                    # 找出新增的行
                    merged = pd.merge(current_df, previous_df, on='cveID', how='left', indicator=True)
                    new_rows = merged[merged['_merge'] == 'left_only'].drop('_merge', axis=1)
                    # 恢复原始列名
                    new_rows = current_df[current_df['cveID'].isin(new_rows['cveID'])]
                    return current_df, new_rows
                else:
                    # 如果没有CVE ID列，使用其他唯一标识符
                    logger.warning('CSV文件中未找到cveID列，将返回所有行')
            
            # 如果没有前一天的文件，返回所有行作为新增
            return current_df, current_df
        except Exception as e:
            logger.error(f'比较CSV文件失败: {e}')
            # 如果比较失败，返回当前文件的所有内容
            current_df = pd.read_csv(current_file)
            return current_df, current_df
    
    def parse_csv_data(self, df):
        """解析CSV数据，转换为模型对象列表"""
        data_list = []
        
        for index, row in df.iterrows():
            # 映射CSV列名到模型字段
            data = {
                'cve_id': row.get('cveID', '').strip() or None,
                'vendor_project': row.get('vendorProject', '').strip() or None,
                'product': row.get('product', '').strip() or None,
                'vulnerability_name': row.get('vulnerabilityName', '').strip() or None,
                'short_description': row.get('shortDescription', '').strip() or None,
                'required_action': row.get('requiredAction', '').strip() or None,
                'known_ransomware_campaign_use': row.get('knownRansomwareCampaignUse', '').strip() or None,
                'notes': row.get('notes', '').strip() or None
            }
            
            # 处理日期字段
            try:
                if pd.notna(row.get('dateAdded')):
                    data['date_added'] = pd.to_datetime(row['dateAdded']).date()
            except:
                pass
            
            try:
                if pd.notna(row.get('dueDate')):
                    data['due_date'] = pd.to_datetime(row['dueDate']).date()
            except:
                pass
            
            data_list.append(data)
        
        return data_list
    
    def update_database(self, data_list, update_type='auto', start_date=None, end_date=None, file_name=None):
        """更新数据库"""
        try:
            # 统计数据
            total_records = len(data_list)
            new_records_count = 0
            
            # 更新数据库
            for data in data_list:
                # 检查是否已存在（使用CVE ID作为唯一标识）
                if data['cve_id']:
                    cisa_obj, created = CISA.objects.update_or_create(
                        cve_id=data['cve_id'],
                        defaults=data
                    )
                    if created:
                        new_records_count += 1
                else:
                    # 如果没有CVE ID，检查是否存在相似记录
                    existing = CISA.objects.filter(
                        vulnerability_name=data['vulnerability_name'],
                        vendor_project=data['vendor_project'],
                        product=data['product']
                    ).first()
                    if not existing:
                        CISA.objects.create(**data)
                        new_records_count += 1
            
            # 记录更新日志
            log = CISALog.objects.create(
                update_type=update_type,
                file_name=file_name,
                start_date=start_date,
                end_date=end_date,
                total_records=total_records,
                new_records=new_records_count,
                status='success'
            )
            
            logger.info(f'数据库更新成功: 总记录{total_records}, 新增{new_records_count}')
            return log
        except Exception as e:
            logger.error(f'数据库更新失败: {e}')
            # 记录失败日志
            log = CISALog.objects.create(
                update_type=update_type,
                file_name=file_name,
                start_date=start_date,
                end_date=end_date,
                total_records=len(data_list) if data_list else 0,
                new_records=0,
                status='failed',
                error_message=str(e)
            )
            raise
    
    def auto_update_daily(self):
        """每日自动更新"""
        try:
            # 下载CSV
            filepath, filename = self.download_csv()
            
            # 比较并获取新增数据
            current_df, new_df = self.compare_with_previous(filepath)
            
            # 解析数据
            data_list = self.parse_csv_data(new_df)
            
            # 更新数据库
            log = self.update_database(data_list, update_type='auto', file_name=filename)
            
            return log
        except Exception as e:
            logger.error(f'每日自动更新失败: {e}')
            raise
    
    def auto_update_hourly(self):
        """每3小时自动更新"""
        try:
            # 下载CSV
            filepath, filename = self.download_csv()
            
            # 读取CSV
            current_df = pd.read_csv(filepath)
            
            # 解析数据
            data_list = self.parse_csv_data(current_df)
            
            # 更新数据库
            log = self.update_database(data_list, update_type='auto', file_name=filename)
            
            return log
        except Exception as e:
            logger.error(f'每3小时自动更新失败: {e}')
            raise
    
    def manual_update(self, start_date=None, end_date=None):
        """手动更新"""
        try:
            # 下载CSV
            filepath, filename = self.download_csv()
            
            # 读取CSV
            current_df = pd.read_csv(filepath)
            
            # 如果指定了日期范围，进行过滤
            if start_date and end_date:
                if 'dateAdded' in current_df.columns:
                    current_df['dateAdded'] = pd.to_datetime(current_df['dateAdded'])
                    current_df = current_df[
                        (current_df['dateAdded'] >= pd.to_datetime(start_date)) & 
                        (current_df['dateAdded'] <= pd.to_datetime(end_date))
                    ]
            
            # 解析数据
            data_list = self.parse_csv_data(current_df)
            
            # 更新数据库
            log = self.update_database(
                data_list, 
                update_type='manual', 
                start_date=start_date, 
                end_date=end_date,
                file_name=filename
            )
            
            return log
        except Exception as e:
            logger.error(f'手动更新失败: {e}')
            raise