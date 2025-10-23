from django.shortcuts import render

def index(request):
    return render(request, 'templates_cisa/index.html', {
        'active_tab': 'cisa',
        'page_title': 'CISA 数据采集与展示',
        'page_description': '美国网络安全和基础设施安全局(CISA)数据监控和分析'
    })
