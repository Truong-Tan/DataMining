"""
Auto Pipeline - Chạy tự động khi crawl xong
1. Crawl raw data
2. Filter & clean
3. Generate final output
"""

import os
import sys
import time
import pandas as pd
import glob

def wait_for_raw_data(timeout=7200):
    """Wait for raw data file to be created"""
    print("⏳ Waiting for crawler to finish...")
    start = time.time()
    
    while time.time() - start < timeout:
        raw_files = glob.glob('data/raw/themuse_raw_*.csv')
        if raw_files and os.path.getsize(raw_files[-1]) > 1000:
            print(f" Raw data found: {raw_files[-1]}")
            return True
        time.sleep(5)
    
    print(" Timeout waiting for raw data")
    return False

def run_pipeline():
    print("="*80)
    print("THEMUSE AUTO PIPELINE")
    print("="*80)
    
    raw_files = glob.glob('data/raw/themuse_raw_*.csv')
    if raw_files:
        raw_file = sorted(raw_files)[-1]
    else:
        raw_file = 'data/raw/themuse_raw.csv'
    if not os.path.exists(raw_file):
        print(f"\n⏳ Waiting for crawler to complete...")
        if not wait_for_raw_data():
            return
    
    # Read raw data
    print(f"\n📂 Reading raw data...")
    df_raw = pd.read_csv(raw_file, encoding='utf-8-sig')
    print(f"  Total jobs: {len(df_raw)}")
    
    print(f"\n{'='*80}")
    print("STEP 1: FILTER & CLEAN DATA")
    print(f"{'='*80}")
    
    df = df_raw.copy()
    
    # Remove exact duplicates
    df_before = len(df)
    df = df.drop_duplicates()
    print(f" Removed {df_before - len(df)} exact duplicates")
    
    # Remove duplicate job+company
    df_before = len(df)
    df = df.drop_duplicates(subset=['job_title', 'company'], keep='first')
    print(f" Removed {df_before - len(df)} duplicate job+company pairs")
    
    # Clean fields
    df['company'] = df['company'].str.strip()
    df = df[df['company'] != 'Unknown']
    df = df[df['company'].str.len() > 2]
    
    df['job_title'] = df['job_title'].str.strip()
    df = df[df['job_title'].str.len() >= 5]
    
    # Fill empty fields
    df['languages'] = df['languages'].fillna('')
    df['technologies'] = df['technologies'].fillna('')
    df['specialization'] = df['specialization'].fillna('Software Engineer')
    
    # Sort by date
    df['posted_date'] = pd.to_datetime(df['posted_date'], errors='coerce')
    df = df.sort_values('posted_date', ascending=False)
    
    # Reorder columns
    df = df[['job_title', 'languages', 'specialization', 'technologies', 'company', 'posted_date', 'source', 'url']]
    df.columns = ['JOB', 'Ngôn ngữ', 'Chuyên ngành', 'Công nghệ', 'Công ty', 'Ngày tuyển', 'Nguồn', 'URL']
    
    cleaned_file = 'data/cleaned/themuse_cleaned.csv'
    os.makedirs('data/cleaned', exist_ok=True)
    df.to_csv(cleaned_file, index=False, encoding='utf-8-sig')
    
    print(f" Cleaned data: {len(df)} records -> {cleaned_file}")
    
    print(f"\n{'='*80}")
    print("STEP 2: GENERATE FINAL DATASET")
    print(f"{'='*80}")
    
    final_df = df[['JOB', 'Ngôn ngữ', 'Chuyên ngành', 'Công nghệ', 'Công ty', 'Ngày tuyển']].copy()
    
    final_file = 'data/final/themuse_final.csv'
    os.makedirs('data/final', exist_ok=True)
    final_df.to_csv(final_file, index=False, encoding='utf-8-sig')
    
    print(f" Final dataset: {len(final_df)} records -> {final_file}")
    
    # Statistics
    print(f"\n{'='*80}")
    print(" DATA STATISTICS")
    print(f"{'='*80}")
    
    print(f"\n Total jobs: {len(final_df)}")
    print(f"  Jobs with languages: {len(final_df[final_df['Ngôn ngữ'] != ''])}/{len(final_df)} ({len(final_df[final_df['Ngôn ngữ'] != ''])/len(final_df)*100:.1f}%)")
    print(f"  Jobs with technologies: {len(final_df[final_df['Công nghệ'] != ''])}/{len(final_df)} ({len(final_df[final_df['Công nghệ'] != ''])/len(final_df)*100:.1f}%)")
    
    # Date distribution
    print(f"\n  Date Distribution:")
    date_dist = final_df['Ngày tuyển'].value_counts().head(10)
    for date, count in date_dist.items():
        print(f"    {date}: {count} jobs")
    
    # Top companies
    print(f"\n  Top 10 Companies:")
    for company, count in final_df['Công ty'].value_counts().head(10).items():
        print(f"    {company}: {count}")
    
    # Top languages
    print(f"\n  Top 10 Languages:")
    lang_counts = {}
    for langs in final_df[final_df['Ngôn ngữ'] != '']['Ngôn ngữ']:
        for lang in str(langs).split(', '):
            if lang and lang != 'nan':
                lang_counts[lang] = lang_counts.get(lang, 0) + 1
    for lang, count in sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"    {lang}: {count}")
    
    # Top specializations
    print(f"\n  Top 10 Specializations:")
    for spec, count in final_df['Chuyên ngành'].value_counts().head(10).items():
        print(f"    {spec}: {count}")
    
    print(f"\n{'='*80}")
    print(" PIPELINE COMPLETED SUCCESSFULLY!")
    print(f"{'='*80}")
    
    print(f"\n📂 Output files:")
    print(f"  1. Raw data:     {raw_file} ({len(df_raw)} jobs)")
    print(f"  2. Cleaned data: {cleaned_file} ({len(df)} jobs)")
    print(f"  3. Final data:   {final_file} ({len(final_df)} jobs)")
    
    print(f"\n Sample data (first 5 rows):")
    print(final_df.head(5).to_string(index=False))
    

if __name__ == '__main__':
    run_pipeline()
