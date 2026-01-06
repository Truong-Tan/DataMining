

import pandas as pd
import os
from datetime import datetime

def filter_and_clean_data(input_file: str, output_file: str = None):
   
    
    print("="*80)
    print("DATA FILTER & CLEANER")
    print("="*80)
    
    
    print(f"\n Reading: {input_file}")
    df = pd.read_csv(input_file, encoding='utf-8-sig')
    print(f"  Initial records: {len(df)}")
    
    
    df_before = len(df)
    df = df.drop_duplicates()
    print(f"\n Removed {df_before - len(df)} exact duplicates")
    
    
    df_before = len(df)
    df = df.drop_duplicates(subset=['job_title', 'company'], keep='first')
    print(f" Removed {df_before - len(df)} duplicate job+company pairs")
    
    
    df['company'] = df['company'].str.strip()
    df = df[df['company'] != 'Unknown']
    df = df[df['company'].str.len() > 2]
    
    
    df['job_title'] = df['job_title'].str.strip()
    df = df[df['job_title'].str.len() >= 5]
    
    
    df_before = len(df)
    df['has_lang'] = df['languages'].notna() & (df['languages'] != '')
    df['has_tech'] = df['technologies'].notna() & (df['technologies'] != '')
    
    tech_keywords = ['software', 'developer', 'engineer', 'programmer', 'architect', 'data', 'ml', 'ai']
    df['title_has_tech'] = df['job_title'].str.lower().str.contains('|'.join(tech_keywords))
    df = df[(df['has_lang']) | (df['has_tech']) | (df['title_has_tech'])]
    df = df.drop(columns=['has_lang', 'has_tech', 'title_has_tech'])
    print(f" Removed {df_before - len(df)} jobs without tech info")
    
    
    df['posted_date'] = pd.to_datetime(df['posted_date'], errors='coerce')
    df = df.sort_values('posted_date', ascending=False)
    
    
    df['languages'] = df['languages'].fillna('')
    df['technologies'] = df['technologies'].fillna('')
    df['specialization'] = df['specialization'].fillna('Software Engineer')
    
    
    df = df[['job_title', 'languages', 'specialization', 'technologies', 'company', 'posted_date', 'source', 'url']]
    df.columns = ['JOB', 'Ngôn ngữ', 'Chuyên ngành', 'Công nghệ', 'Công ty', 'Ngày tuyển', 'Nguồn', 'URL']
    
    
    if output_file is None:
        output_file = input_file.replace('raw', 'cleaned').replace('.csv', '_cleaned.csv')
    
    output_dir = os.path.dirname(output_file)
    os.makedirs(output_dir, exist_ok=True)
    
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"\n{'='*80}")
    print(f" CLEANED DATA SAVED")
    print(f"  Output: {output_file}")
    print(f"  Final records: {len(df)}")
    print(f"{'='*80}")
    
    
    print(f"\n DATA QUALITY:")
    print(f"  Jobs with languages: {len(df[df['Ngôn ngữ'] != ''])}/{len(df)} ({len(df[df['Ngôn ngữ'] != ''])/len(df)*100:.1f}%)")
    print(f"  Jobs with technologies: {len(df[df['Công nghệ'] != ''])}/{len(df)} ({len(df[df['Công nghệ'] != ''])/len(df)*100:.1f}%)")
    
    print(f"\n  Top 10 Companies:")
    for company, count in df['Công ty'].value_counts().head(10).items():
        print(f"    {company}: {count}")
    
    print(f"\n  Top 10 Specializations:")
    for spec, count in df['Chuyên ngành'].value_counts().head(10).items():
        print(f"    {spec}: {count}")
    
    print(f"\n  Top 10 Languages:")
    lang_counts = {}
    for langs in df[df['Ngôn ngữ'] != '']['Ngôn ngữ']:
        for lang in str(langs).split(', '):
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
    for lang, count in sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"    {lang}: {count}")
    
    print(f"\n  Top 10 Technologies:")
    tech_counts = {}
    for techs in df[df['Công nghệ'] != '']['Công nghệ']:
        for tech in str(techs).split(', '):
            tech_counts[tech] = tech_counts.get(tech, 0) + 1
    for tech, count in sorted(tech_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"    {tech}: {count}")
    
    return output_file


if __name__ == '__main__':
    import glob
    
    raw_files = glob.glob('data/raw/themuse_raw_*.csv')
    if raw_files:
        input_file = sorted(raw_files)[-1]
    else:
        input_file = 'data/raw/themuse_raw.csv'
    
    output_file = 'data/cleaned/themuse_cleaned.csv'
    
    if os.path.exists(input_file):
        filter_and_clean_data(input_file, output_file)
    else:
        print(f"Error: File not found: {input_file}")
