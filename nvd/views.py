from django.shortcuts import render

def index(request):
    return render(request, 'templates_nvd/index.html', {
        'active_tab': 'nvd',
        'page_title': 'NVD 数据平台',
        'page_description': '国家漏洞数据库(NVD)信息查询与分析'
    })
