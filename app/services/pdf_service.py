import os
from jinja2 import Environment, FileSystemLoader
from playwright.async_api import async_playwright

def calculate_rowspans(payload: dict):
    sections = payload.get("sections", [])
    for section in sections:
        tables = section.get("section_data", {}).get("section_tables", [])
        for table in tables:
            rows = table.get("data", [])
            if not rows:
                continue
            
            keys = list(rows[0].keys())
            
            for key in keys:
                if key.lower() in ['sr_no', 'sr. no.'] or key.endswith('_span'):
                    continue
                
                last_val = None
                span_row_index = 0
                
                for i, row in enumerate(rows):
                    # FIX: Use 'None' with capital N
                    raw_val = row.get(key)
                    curr_val = str(raw_val).strip() if raw_val is not None else ""
                    
                    if i > 0 and curr_val == last_val and curr_val != "":
                        rows[span_row_index][f"{key}_span"] = rows[span_row_index].get(f"{key}_span", 1) + 1
                        row[f"{key}_span"] = 0
                    else:
                        row[f"{key}_span"] = 1
                        span_row_index = i
                        last_val = curr_val
    return payload


async def generate_pdf_from_payload(payload: dict):
    payload = calculate_rowspans(payload)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    template_path = os.path.join(base_dir, "templates")

    env = Environment(loader=FileSystemLoader(template_path))
    template = env.get_template("attachment_1.html")
    html_content = template.render(data=payload)
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.set_content(html_content, wait_until="domcontentloaded")
        
        header_table_html = await page.evaluate(
            '() => document.querySelector(".fixed-header table")?.outerHTML || ""'
        )
        if header_table_html:
            await page.add_style_tag(content=".fixed-header { display: none !important; }")
            header_template = f"""
                <style>
                .pdf-header-wrap {{ 
                    width: 100%; 
                    padding: 0 30px; 
                    font-family: Arial, sans-serif; 
                }}
                .pdf-header-wrap table {{ 
                    width: 100%; 
                    border-collapse: collapse; 
                    border: 1px solid #000; 
                }}
                .pdf-header-wrap td {{ 
                    border: 1px solid #000; 
                    padding: 5px; 
                    font-size: 10px; 
                }}
                </style>
                <div class="pdf-header-wrap">{header_table_html}</div>
            """
            
            pdf_bytes = await page.pdf(
                format="A4",
                print_background=True,
                display_header_footer=True,
                header_template=header_template,
                footer_template='<div style="font-size:10px; width:100%; text-align:center;">Page <span class="pageNumber"></span> of <span class="totalPages"></span></div>',
                margin={"top": "160px", "right": "30px", "bottom": "75px", "left": "30px"},
                prefer_css_page_size=False
            )
        else:
            pdf_bytes = await page.pdf(format="A4", print_background=True)

        await browser.close()

    return pdf_bytes