import time
import schedule
import logging
from django.core.management.base import BaseCommand
from django.utils import timezone
from .cisa_update_manager import CISAUpdateManager

# 配置日志
logger = logging.getLogger(__name__)

class CISA_Scheduler:
    def __init__(self):
        self.update_manager = CISAUpdateManager()
        self.running = False
    
    def run_daily_update(self):
        """每日10点执行更新"""
        try:
            logger.info('开始执行每日CISA数据更新...')
            self.update_manager.auto_update_daily()
            logger.info('每日CISA数据更新完成')
        except Exception as e:
            logger.error(f'每日CISA数据更新失败: {e}')
    
    def run_hourly_update(self):
        """每3小时执行更新"""
        try:
            logger.info('开始执行每3小时CISA数据更新...')
            self.update_manager.auto_update_hourly()
            logger.info('每3小时CISA数据更新完成')
        except Exception as e:
            logger.error(f'每3小时CISA数据更新失败: {e}')
    
    def setup_schedule(self):
        """设置定时任务"""
        # 每日10点执行
        schedule.every().day.at("10:00").do(self.run_daily_update)
        
        # 每3小时执行一次
        schedule.every(3).hours.do(self.run_hourly_update)
        
        logger.info('CISA数据更新定时任务已设置')
    
    def start(self):
        """启动调度器"""
        self.setup_schedule()
        self.running = True
        
        logger.info('CISA数据更新调度器已启动')
        
        try:
            while self.running:
                schedule.run_pending()
                time.sleep(60)  # 每分钟检查一次
        except KeyboardInterrupt:
            logger.info('CISA数据更新调度器已停止')
        except Exception as e:
            logger.error(f'调度器运行出错: {e}')
    
    def stop(self):
        """停止调度器"""
        self.running = False
        logger.info('CISA数据更新调度器已停止')

# 为了在Django管理命令中使用
class Command(BaseCommand):
    help = '启动CISA数据更新调度器'
    
    def handle(self, *args, **options):
        scheduler = CISA_Scheduler()
        scheduler.start()