from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.core.files.base import ContentFile
from django.http import FileResponse
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

from .forms import (
    CollectedDataForm, EvidenceForm, FindingForm, InvestigationForm,
)
from .models import (
    Category, CollectedData, Evidence, Finding, Investigation, Report,
)


def ensure_checklist_seed():
    seed = [
        ('Organization Information', 'Public business structure and presence.', [
            'Company / Organization Name', 'Official Website', 'Business Type',
            'Services and Products', 'Office Locations', 'Branch Information',
            'Business Partners', 'Publicly Announced Projects', 'Official Contact Information',
        ]),
        ('Domain Information', 'Public DNS and domain information.', [
            'Main Domain', 'Subdomains', 'Domain Registrar', 'Domain Creation Date',
            'Domain Expiry Date', 'DNS Records', 'Nameservers',
            'Historical DNS Information', 'SSL/TLS Certificate Information',
            'Certificate Transparency Records',
        ]),
        ('Hosting and IP Information', 'Publicly observable hosting and network infrastructure.', [
            'Website IP Address', 'Hosting Provider', 'Hosting Country / Region',
            'ASN Information', 'Network Provider', 'CDN Provider',
            'Reverse DNS Information', 'Publicly Documented Hosting History',
        ]),
        ('Website Technology Information', 'Publicly observable website technologies.', [
            'Programming Language', 'CMS', 'Web Server', 'JavaScript Framework',
            'Database Technology', 'Analytics Tools', 'Third-party Plugins',
            'Website Security Headers', 'TLS Configuration',
        ]),
        ('Email and Communication Information', 'Public email configuration and channels.', [
            'Official Email Addresses', 'Email Domain', 'MX Records', 'SPF Records',
            'DKIM Configuration', 'DMARC Configuration', 'Public Contact Forms',
            'Official Support Channels',
        ]),
        ('Public Employee and Management Information', 'Appropriate professional information only.', [
            'Management Names and Roles', 'Publicly Listed Employee Names',
            'Department Information', 'Official LinkedIn Company Page',
            'Public Professional Profiles', 'Public Job Vacancies',
            'Official Organizational Structure',
        ]),
        ('Public Documents and Metadata', 'Public documents and unintended metadata exposure.', [
            'PDF Documents', 'Public Reports', 'Company Brochures',
            'Public Presentations', 'Public Job Descriptions', 'Document Metadata',
            'Publicly Exposed Internal Information',
        ]),
        ('Public Code and Development Information', 'Public development resources.', [
            'Official GitHub Organization', 'Public GitHub Repositories',
            'Public Documentation', 'Technology References', 'Public API Documentation',
            'Accidentally Published Secrets or Credentials',
        ]),
        ('Third-party and Business Relationships', 'External services and dependencies.', [
            'Payment Service Providers', 'Cloud Service Providers',
            'Email Service Providers', 'CDN Providers', 'External APIs',
            'Business Partners', 'Software Vendors', 'External Authentication Providers',
        ]),
        ('Security and Reputation Information', 'Public security incidents and reputation information.', [
            'Historical Security Incidents', 'Public Vulnerability Disclosures',
            'Security Advisories', 'Phishing Reports', 'Website Reputation',
            'Public Breach Notifications', 'Security Headers',
            'Publicly Disclosed Outdated Software',
        ]),
    ]
    for category_order, (name, description, items) in enumerate(seed, start=1):
        category, _ = Category.objects.get_or_create(
            name=name,
            defaults={'description': description, 'display_order': category_order},
        )
        for item_order, item_name in enumerate(items, start=1):
            priority = (
                'high'
                if item_name in {
                    'Main Domain', 'Subdomains', 'DNS Records', 'Nameservers',
                    'SSL/TLS Certificate Information', 'Certificate Transparency Records',
                    'Website IP Address', 'Hosting Provider', 'ASN Information',
                    'Website Security Headers', 'TLS Configuration',
                    'Official GitHub Organization', 'Public GitHub Repositories',
                    'Historical Security Incidents', 'Public Vulnerability Disclosures',
                    'Security Advisories', 'Publicly Disclosed Outdated Software',
                }
                or category_order in (1, 2, 3, 4, 5, 8, 10)
                else 'medium'
            )
            item, _ = category.items.get_or_create(
                name=item_name,
                defaults={
                    'description': '',
                    'priority': priority,
                    'display_order': item_order,
                },
            )
            if item.priority != priority or item.display_order != item_order:
                item.priority = priority
                item.display_order = item_order
                item.save(update_fields=['priority', 'display_order'])


def dashboard(request):
    ensure_checklist_seed()
    investigations = Investigation.objects.all()
    query = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()
    if query:
        investigations = investigations.filter(
            Q(name__icontains=query) |
            Q(organization__icontains=query) |
            Q(target_domain__icontains=query)
        )
    if status:
        investigations = investigations.filter(status=status)
    create_form = InvestigationForm()
    create_form_data = request.session.pop('create_form_data', None)
    if create_form_data:
        create_form = InvestigationForm(initial=create_form_data)
    context = {
        'investigations': investigations,
        'total_count': Investigation.objects.count(),
        'completed_count': Investigation.objects.filter(status='completed').count(),
        'in_progress_count': Investigation.objects.filter(status='in_progress').count(),
        'finding_count': Finding.objects.count(),
        'create_form': create_form,
        'open_create_modal': request.GET.get('open_create') == '1',
    }
    return render(request, 'investigations/dashboard.html', context)


def create_investigation(request):
    if request.method == 'POST':
        submitted = request.POST.copy()
        if not submitted.get('status'):
            submitted['status'] = 'draft'
        form = InvestigationForm(submitted)
        if form.is_valid():
            investigation = form.save()
            messages.success(request, 'Investigation created successfully.')
            return redirect(investigation)
        request.session['create_form_data'] = submitted.dict()
        messages.error(request, 'Please complete Name, Organization, and Target domain.')
        return redirect('/investigations/?open_create=1')
    return redirect('/investigations/?open_create=1')


def legacy_investigation_redirect(request, pk):
    investigation = get_object_or_404(Investigation, pk=pk)
    return redirect(investigation)


def edit_investigation(request, public_id):
    investigation = get_object_or_404(Investigation, public_id=public_id)
    if request.method == 'POST':
        form = InvestigationForm(request.POST, instance=investigation)
        if form.is_valid():
            form.save()
            messages.success(request, 'Investigation updated successfully.')
            return redirect(investigation)
    else:
        form = InvestigationForm(instance=investigation)
    return render(request, 'investigations/form.html', {
        'form': form, 'title': 'Edit Investigation', 'investigation': investigation,
    })


@require_POST
def delete_investigation(request, public_id):
    investigation = get_object_or_404(Investigation, public_id=public_id)
    investigation.delete()
    messages.success(request, 'Investigation deleted.')
    return redirect('investigation_dashboard')


def investigation_workspace(request, public_id):
    ensure_checklist_seed()
    investigation = get_object_or_404(Investigation, public_id=public_id)
    categories = Category.objects.prefetch_related('items')
    collected_by_item = {
        data.checklist_item_id: data
        for data in investigation.collected_data.select_related('checklist_item')
    }
    category_payload = []
    for category in categories:
        rows = []
        for item in category.items.all():
            data = collected_by_item.get(item.pk)
            saved = bool(
                data
                and (
                    data.collected_value.strip()
                    or data.source_url
                    or data.notes.strip()
                    or data.status in ('completed', 'not_applicable')
                )
            )
            rows.append({'item': item, 'data': data, 'saved': saved})
        category_payload.append({
            'category': category,
            'rows': rows,
            'saved_count': sum(1 for row in rows if row['saved']),
            'completed_count': sum(
                1 for row in rows
                if row['data'] and row['data'].status == 'completed'
            ),
            'pending_count': sum(
                1 for row in rows
                if row['data'] is None or row['data'].status == 'pending'
            ),
            'na_count': sum(
                1 for row in rows
                if row['data'] and row['data'].status == 'not_applicable'
            ),
        })
    total_items = sum(len(payload['rows']) for payload in category_payload)
    completed_items = CollectedData.objects.filter(
        investigation=investigation, status='completed',
    ).count()
    progress = round((completed_items / total_items * 100) if total_items else 0)
    return render(request, 'investigations/workspace_v2.html', {
        'investigation': investigation,
        'categories': category_payload,
        'progress': progress,
        'findings': investigation.findings.all()[:10],
        'completed_items_count': completed_items,
        'pending_items_count': CollectedData.objects.filter(
            investigation=investigation, status='pending',
        ).count(),
        'not_applicable_count': CollectedData.objects.filter(
            investigation=investigation, status='not_applicable',
        ).count(),
        'evidence_count': investigation.evidence.count(),
        'report_count': investigation.reports.count(),
    })


def checklist_detail(request, public_id, category_id):
    investigation = get_object_or_404(Investigation, public_id=public_id)
    category = get_object_or_404(Category, pk=category_id)
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        item = category.items.filter(pk=item_id).first()
        if item:
            collected, _ = CollectedData.objects.get_or_create(
                investigation=investigation, checklist_item=item,
            )
            form = CollectedDataForm(request.POST, instance=collected)
            if form.is_valid():
                form.save()
                evidence_file = request.FILES.get('evidence_file')
                if evidence_file:
                    from .models import Evidence
                    Evidence.objects.create(
                        investigation=investigation,
                        collected_data=collected,
                        file=evidence_file,
                        description=f'Evidence for {item.name}',
                        source_url=request.POST.get('source_url', ''),
                    )
                messages.success(request, f'{item.name} saved.')
                if request.POST.get('next') == 'workspace':
                    return redirect(investigation)
                return redirect('checklist_detail', public_id=public_id, category_id=category_id)
    collected_map = {
        data.checklist_item_id: data
        for data in investigation.collected_data.filter(checklist_item__category=category)
    }
    checklist_rows = [
        {
            'item': item,
            'data': collected_map.get(item.pk),
        }
        for item in category.items.all()
    ]
    return render(request, 'investigations/checklist_detail.html', {
        'investigation': investigation,
        'category': category,
        'checklist_rows': checklist_rows,
    })


def create_finding(request, public_id):
    investigation = get_object_or_404(Investigation, public_id=public_id)
    if request.method == 'POST':
        form = FindingForm(request.POST)
        if form.is_valid():
            finding = form.save(commit=False)
            finding.investigation = investigation
            finding.save()
            messages.success(request, 'Finding created successfully.')
            return redirect(investigation)
    else:
        form = FindingForm()
    return render(request, 'investigations/finding_form.html', {
        'form': form, 'investigation': investigation, 'title': 'Create Finding',
    })


def edit_finding(request, public_id, finding_id):
    investigation = get_object_or_404(Investigation, public_id=public_id)
    finding = get_object_or_404(Finding, pk=finding_id, investigation=investigation)
    if request.method == 'POST':
        form = FindingForm(request.POST, instance=finding)
        if form.is_valid():
            form.save()
            messages.success(request, 'Finding updated successfully.')
            return redirect(investigation)
    else:
        form = FindingForm(instance=finding)
    return render(request, 'investigations/finding_form.html', {
        'form': form, 'investigation': investigation, 'title': 'Edit Finding',
    })


def create_evidence(request, public_id):
    investigation = get_object_or_404(Investigation, public_id=public_id)
    if request.method == 'POST':
        form = EvidenceForm(request.POST, request.FILES)
        if form.is_valid():
            evidence = form.save(commit=False)
            evidence.investigation = investigation
            evidence.save()
            messages.success(request, 'Evidence uploaded successfully.')
            return redirect(investigation)
    else:
        form = EvidenceForm()
        form.fields['collected_data'].queryset = investigation.collected_data.all()
    return render(request, 'investigations/evidence_form.html', {
        'form': form, 'investigation': investigation,
    })


def create_report(request, public_id):
    investigation = get_object_or_404(Investigation, public_id=public_id)
    if request.method == 'POST':
        version = investigation.reports.count() + 1
        report = Report.objects.create(
            investigation=investigation,
            title=f'{investigation.name} - OSINT Report',
            version=version,
        )
        buffer = BytesIO()
        document = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = [
            Paragraph('OSINT Investigation Report', styles['Title']),
            Spacer(1, 12),
            Paragraph(f'<b>Investigation:</b> {investigation.name}', styles['Normal']),
            Paragraph(f'<b>Organization:</b> {investigation.organization}', styles['Normal']),
            Paragraph(f'<b>Target Domain:</b> {investigation.target_domain}', styles['Normal']),
            Paragraph(f'<b>Scope:</b> {investigation.scope or "Not specified"}', styles['Normal']),
            Paragraph(f'<b>Authorization Notes:</b> {investigation.authorization_notes or "Not specified"}', styles['Normal']),
            Spacer(1, 16),
            Paragraph('Collected Information', styles['Heading2']),
        ]
        for data in investigation.collected_data.select_related('checklist_item', 'checklist_item__category'):
            story.append(Paragraph(
                f"<b>{data.checklist_item.category.name} - {data.checklist_item.name}</b>",
                styles['Heading3'],
            ))
            story.append(Paragraph(data.collected_value or 'No information entered', styles['Normal']))
            if data.source_url:
                story.append(Paragraph(f'Source: {data.source_url}', styles['Normal']))
        story.append(Spacer(1, 16))
        story.append(Paragraph('Findings', styles['Heading2']))
        for finding in investigation.findings.all():
            story.append(Paragraph(f"<b>{finding.title} - {finding.get_severity_display()}</b>", styles['Heading3']))
            story.append(Paragraph(finding.description, styles['Normal']))
            story.append(Paragraph(f'Recommendation: {finding.recommendation or "None recorded"}', styles['Normal']))
        if not investigation.findings.exists():
            story.append(Paragraph('No findings recorded.', styles['Normal']))
        document.build(story)
        report.pdf_file.save(
            f"OSINT-Report-v{version}-{investigation.pk}.pdf",
            ContentFile(buffer.getvalue()),
            save=True,
        )
        messages.success(request, f'Report record version {version} created.')
    return render(request, 'investigations/report.html', {
        'investigation': investigation,
        'report': investigation.reports.first(),
    })


def download_report(request, public_id, report_id):
    investigation = get_object_or_404(Investigation, public_id=public_id)
    report = get_object_or_404(Report, pk=report_id, investigation=investigation)
    if not report.pdf_file:
        messages.error(request, 'This report has no PDF file.')
        return redirect('create_report', public_id=public_id)
    return FileResponse(report.pdf_file.open('rb'), as_attachment=True, filename=report.pdf_file.name.rsplit('/', 1)[-1])
