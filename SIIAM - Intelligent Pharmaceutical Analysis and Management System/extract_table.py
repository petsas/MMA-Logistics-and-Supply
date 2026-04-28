import pdfplumber
import csv
import sys

def extract_tables_from_pdf(pdf_path):
    """Extract all tables from PDF"""
    tables_data = []
    
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            print(f"Processing page {i+1}/{len(pdf.pages)}")
            
            # Extract tables from the page
            tables = page.extract_tables()
            
            if tables:
                for j, table in enumerate(tables):
                    print(f"  Found table {j+1} on page {i+1}")
                    tables_data.append({
                        'page': i+1,
                        'table_num': j+1,
                        'data': table
                    })
    
    return tables_data

def find_principi_attivi_table(tables_data):
    """Find the table containing 'principi attivi per sistemi'"""
    for table_info in tables_data:
        table = table_info['data']
        
        # Check first few rows for relevant keywords
        for row in table[:5]:
            if row:
                row_text = ' '.join([str(cell) if cell else '' for cell in row]).lower()
                if 'principi attivi' in row_text and 'sistemi' in row_text:
                    print(f"Found matching table on page {table_info['page']}, table {table_info['table_num']}")
                    return table_info
    
    # If not found with exact match, try broader search
    for table_info in tables_data:
        table = table_info['data']
        for row in table[:3]:
            if row:
                row_text = ' '.join([str(cell) if cell else '' for cell in row]).lower()
                if 'principi' in row_text or 'sistemi' in row_text:
                    print(f"Found potentially relevant table on page {table_info['page']}, table {table_info['table_num']}")
                    print(f"First row: {row_text}")
                    return table_info
    
    return None

def save_table_to_csv(table_info, output_path):
    """Save table data to CSV"""
    table = table_info['data']
    
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        for row in table:
            # Clean None values and convert to string
            clean_row = [str(cell) if cell is not None else '' for cell in row]
            writer.writerow(clean_row)
    
    print(f"Table saved to {output_path}")

def main():
    pdf_path = '/Users/mattia/Desktop/SIIAM/Lazio_Osmed_2024.pdf'
    
    print("Extracting tables from PDF...")
    tables_data = extract_tables_from_pdf(pdf_path)
    print(f"\nTotal tables found: {len(tables_data)}")
    
    print("\nSearching for 'principi attivi per sistemi' table...")
    target_table = find_principi_attivi_table(tables_data)
    
    if target_table:
        output_path = '/Users/mattia/Desktop/SIIAM/principi_attivi_sistemi.csv'
        save_table_to_csv(target_table, output_path)
        print("\nExtraction complete!")
    else:
        print("\nTable not found. Saving all tables for inspection...")
        
        # Save all tables
        for idx, table_info in enumerate(tables_data):
            output_path = f'/Users/mattia/Desktop/SIIAM/table_page_{table_info["page"]}_table_{table_info["table_num"]}.csv'
            save_table_to_csv(table_info, output_path)
        
        print(f"\nAll {len(tables_data)} tables saved individually for inspection.")

if __name__ == '__main__':
    main()
