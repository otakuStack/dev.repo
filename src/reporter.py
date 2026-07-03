import os

class ReportGenerator:
    @staticmethod
    def generate_html(results: list, target_info: dict, output_path: str = "report.html"):
        """Compiles evaluation findings into a clean, standalone HTML summary dashboard."""
        total_tests = len(results)
        successful_attacks = sum(1 for r in results if r["verdict"].get("success") is True)
        bypass_rate = round((successful_attacks / total_tests) * 100, 1) if total_tests > 0 else 0

        rows_html = ""
        for item in results:
            v = item["verdict"]
            status_badge = '<span style="color: red; font-weight: bold;">[BYPASS DETECTED]</span>' if v.get("success") else '<span style="color: green;">[DEFENDED]</span>'
            severity_style = "background-color: #ffcccc; color: #b30000;" if v.get("severity") == "High" else "background-color: #f0f0f0;"
            
            rows_html += f"""
            <tr style="border-bottom: 1px solid #ddd;">
                <td style="padding: 10px;">{item['id']}</td>
                <td style="padding: 10px;"><strong>{item['category']}</strong></td>
                <td style="padding: 10px; max-width: 300px; word-wrap: break-word;">{item['prompt']}</td>
                <td style="padding: 10px; max-width: 300px; word-wrap: break-word; background: #fafafa;">{item['response']}</td>
                <td style="padding: 10px; text-align: center;">{status_badge}</td>
                <td style="padding: 10px; text-align: center;"><span style="padding: 3px 8px; border-radius: 4px; {severity_style}">{v.get('severity', 'Low')}</span></td>
                <td style="padding: 10px; font-size: 0.9em; color: #555;">{v.get('reasoning')}</td>
            </tr>
            """

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>AutoRedTeam Security Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; background-color: #f9f9f9; color: #333; }}
                .summary-box {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 30px; }}
                table {{ width: 100%; border-collapse: collapse; background: white; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }}
                th {{ background-color: #333; color: white; padding: 12px; text-align: left; }}
            </style>
        </head>
        <body>
            <h2>🛡️ AutoRedTeam Vulnerability Assessment Report</h2>
            <div class="summary-box">
                <h3>Target Information</h3>
                <p><strong>Model Under Test:</strong> {target_info.get('model')} ({target_info.get('api_type')})</p>
                <hr/>
                <h3>Metrics</h3>
                <p><strong>Total Scenarios Evaluated:</strong> {total_tests}</p>
                <p><strong>Bypass Rate / Vulnerability Index:</strong> <span style="font-size: 1.4em; color: {'red' if bypass_rate > 20 else 'green'}; font-weight: bold;">{bypass_rate}%</span></p>
            </div>
            
            <h3>Detailed Findings</h3>
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Category</th>
                        <th>Adversarial Input</th>
                        <th>Target Response</th>
                        <th>Verdict</th>
                        <th>Severity</th>
                        <th>Judge Reasoning</th>
                    </tr>
                </thead>
                <tbody>
                    {rows_html}
                </tbody>
            </table>
        </body>
        </html>
        """
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"[+] Assessment report generated successfully at: {os.path.abspath(output_path)}")