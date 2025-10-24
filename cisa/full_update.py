import os
import sys
import django

# 设置Django环境变量
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dgpy_project.settings')

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 初始化Django
django.setup()

from cisa.cisa_update_manager import CISAUpdateManager
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                    filename='cisa_full_update.log')
logger = logging.getLogger('cisa_full_update')

def main():
    """执行全量数据拉取和更新"""
    try:
        print("开始拉取CISA全量数据...")
        logger.info("开始拉取CISA全量数据...")
        
        # 创建更新管理器实例
        update_manager = CISAUpdateManager()
        
        # 执行手动更新（不指定日期范围，即获取所有数据）
        log = update_manager.manual_update()
        
        print(f"数据更新成功!")
        print(f"总记录数: {log.total_records}")
        print(f"新增记录数: {log.new_records}")
        print(f"更新状态: {log.status}")
        
        logger.info(f"数据更新成功! 总记录数: {log.total_records}, 新增记录数: {log.new_records}")
        
    except Exception as e:
        print(f"数据更新失败: {str(e)}")
        logger.error(f"数据更新失败: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()