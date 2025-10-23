from django.shortcuts import render

def index(request):
    return render(request, 'templates_cve/index.html', {
        'active_tab': 'cve',
        'page_title': 'CVE 漏洞数据',
        'page_description': '通用漏洞披露(CVE)数据库监控和管理'
    })
