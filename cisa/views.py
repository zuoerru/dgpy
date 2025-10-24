from django.shortcuts import render, redirect, HttpResponse
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import JsonResponse
from datetime import datetime, timedelta
import json
from .models import CISA, CISALog
from .cisa_update_manager import CISAUpdateManager

def index(request):
    # 获取分页参数
    page_size = request.GET.get('page_size', '20')
    page_size = int(page_size) if page_size in ['20', '30', '50', '100'] else 20
    
    # 获取数据列表
    cisa_list = CISA.objects.all().order_by('-date_added')
    
    # 分页处理
    paginator = Paginator(cisa_list, page_size)
    page = request.GET.get('page', 1)
    
    try:
        cisa_data = paginator.page(page)
    except PageNotAnInteger:
        cisa_data = paginator.page(1)
    except EmptyPage:
        cisa_data = paginator.page(paginator.num_pages)
    
    context = {
        'active_tab': 'cisa',
        'page_title': 'CISA 数据采集与展示',
        'page_description': '美国网络安全和基础设施安全局(CISA)数据监控和分析',
        'cisa_data': cisa_data,
        'page_size': page_size,
        'page_sizes': [20, 30, 50, 100]
    }
    
    return render(request, 'templates_cisa/index.html', context)

def manual_update(request):
    """手动更新API"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            start_date_str = data.get('start_date')
            end_date_str = data.get('end_date')
            
            # 解析日期
            start_date = None
            end_date = None
            
            if start_date_str:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            if end_date_str:
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            
            # 执行手动更新
            update_manager = CISAUpdateManager()
            log = update_manager.manual_update(start_date, end_date)
            
            return JsonResponse({
                'success': True,
                'message': '更新成功',
                'data': {
                    'total_records': log.total_records,
                    'new_records': log.new_records,
                    'update_time': log.update_time.strftime('%Y-%m-%d %H:%M:%S')
                }
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'更新失败: {str(e)}'
            }, status=500)
    
    return JsonResponse({'success': False, 'message': '不支持的请求方法'}, status=405)

def get_update_logs(request):
    """获取更新日志API"""
    try:
        logs = CISALog.objects.all().order_by('-update_time')[:50]  # 限制返回最近50条
        
        log_data = []
        for log in logs:
            log_data.append({
                'id': log.id,
                'update_type': '自动更新' if log.update_type == 'auto' else '手动更新',
                'update_time': log.update_time.strftime('%Y-%m-%d %H:%M:%S'),
                'file_name': log.file_name,
                'start_date': log.start_date.strftime('%Y-%m-%d') if log.start_date else None,
                'end_date': log.end_date.strftime('%Y-%m-%d') if log.end_date else None,
                'total_records': log.total_records,
                'new_records': log.new_records,
                'status': '成功' if log.status == 'success' else '失败',
                'error_message': log.error_message
            })
        
        return JsonResponse({
            'success': True,
            'data': log_data
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'获取日志失败: {str(e)}'
        }, status=500)

def get_cisa_data(request):
    """获取CISA数据API（用于前端自动刷新）"""
    try:
        # 获取分页参数
        page_size = request.GET.get('page_size', '20')
        page_size = int(page_size) if page_size in ['20', '30', '50', '100'] else 20
        page = request.GET.get('page', 1)
        
        # 获取数据列表
        cisa_list = CISA.objects.all().order_by('-date_added')
        
        # 分页处理
        paginator = Paginator(cisa_list, page_size)
        
        try:
            cisa_data = paginator.page(page)
        except PageNotAnInteger:
            cisa_data = paginator.page(1)
        except EmptyPage:
            cisa_data = paginator.page(paginator.num_pages)
        
        # 构建返回数据
        items = []
        for item in cisa_data:
            items.append({
                'id': item.id,
                'cve_id': item.cve_id or '',
                'vendor_project': item.vendor_project or '',
                'product': item.product or '',
                'vulnerability_name': item.vulnerability_name or '',
                'date_added': item.date_added.strftime('%Y-%m-%d') if item.date_added else '',
                'short_description': item.short_description or '',
                'due_date': item.due_date.strftime('%Y-%m-%d') if item.due_date else '',
                'known_ransomware_campaign_use': item.known_ransomware_campaign_use or ''
            })
        
        return JsonResponse({
            'success': True,
            'data': {
                'items': items,
                'total': paginator.count,
                'page': cisa_data.number,
                'pages': paginator.num_pages
            }
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'获取数据失败: {str(e)}'
        }, status=500)
