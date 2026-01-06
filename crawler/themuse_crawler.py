"""
The Muse Crawler v2 - Fixed Date Parsing
Crawl tech jobs from themuse.com with REAL dates from website
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import re
import os
from datetime import datetime, timedelta
from typing import List, Dict

class TheMuseCrawler:
    def __init__(self, fetch_details=True):
        self.base_url = "https://www.themuse.com"
        self.fetch_details = fetch_details
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
        })
        
        # Categories to crawl
        self.categories = [
            ("software_engineering", "Software Engineering"),
            ("data_analytics", "Data and Analytics"),
        ]
        
        # Enhanced language patterns
        self.languages = {
            'Python': r'\b(python|django|flask|fastapi|pandas|numpy|pyspark)\b',
            'Java': r'\b(java|spring|hibernate|maven|gradle)\b',
            'JavaScript': r'\b(javascript|js|node\.?js|react|angular|vue|next\.?js)\b',
            'TypeScript': r'\b(typescript|ts)\b',
            'C#': r'\b(c#|csharp|\.net|dotnet|asp\.net)\b',
            'C++': r'\b(c\+\+|cpp)\b',
            'C': r'\b(\bc\b|clang)\b',
            'Go': r'\b(golang|go\b)\b',
            'Ruby': r'\b(ruby|rails|rspec)\b',
            'PHP': r'\b(php|laravel|symfony)\b',
            'Swift': r'\b(swift|ios|swiftui)\b',
            'Kotlin': r'\b(kotlin|android)\b',
            'Rust': r'\b(rust)\b',
            'R': r'\b(r\s|r,|\sr\b|rstudio)\b',
            'Scala': r'\b(scala|spark|akka)\b',
            'SQL': r'\b(sql|mysql|postgresql|postgres|oracle|t-sql)\b',
            'HTML/CSS': r'\b(html|css|sass|scss|less)\b',
            'Shell': r'\b(bash|shell|powershell|zsh)\b',
        }
        
        # Technology patterns
        self.technologies = {
            'React': r'\b(react|reactjs|react\.js)\b',
            'Angular': r'\b(angular|angularjs)\b',
            'Vue': r'\b(vue|vuejs|vue\.js)\b',
            'Node.js': r'\b(node\.?js|nodejs|express\.?js)\b',
            'Spring': r'\b(spring|spring boot|springboot)\b',
            'Django': r'\b(django)\b',
            'Flask': r'\b(flask)\b',
            'Docker': r'\b(docker)\b',
            'Kubernetes': r'\b(kubernetes|k8s)\b',
            'AWS': r'\b(aws|amazon web services|ec2|s3|lambda)\b',
            'Azure': r'\b(azure|microsoft azure)\b',
            'GCP': r'\b(gcp|google cloud)\b',
            'MongoDB': r'\b(mongodb|mongo)\b',
            'PostgreSQL': r'\b(postgresql|postgres)\b',
            'MySQL': r'\b(mysql)\b',
            'Redis': r'\b(redis)\b',
            'GraphQL': r'\b(graphql)\b',
            'REST API': r'\b(rest\s?api|restful)\b',
            'Machine Learning': r'\b(machine learning|ml|deep learning)\b',
            'Git': r'\b(git|github|gitlab)\b',
        }
        
        # Specialization mapping
        self.specializations = {
            'backend': 'Backend Developer',
            'frontend': 'Frontend Developer',
            'fullstack': 'Fullstack Developer',
            'full-stack': 'Fullstack Developer',
            'full stack': 'Fullstack Developer',
            'mobile': 'Mobile Developer',
            'ios': 'iOS Developer',
            'android': 'Android Developer',
            'devops': 'DevOps Engineer',
            'data engineer': 'Data Engineer',
            'data scientist': 'Data Scientist',
            'machine learning': 'ML Engineer',
            'ml engineer': 'ML Engineer',
            'qa': 'QA Engineer',
            'test': 'QA Engineer',
        }
    
    def extract_languages(self, text: str) -> str:
        """Extract programming languages from text"""
        if not text:
            return ''
        
        text_lower = text.lower()
        found = set()
        
        for lang, pattern in self.languages.items():
            if re.search(pattern, text_lower, re.IGNORECASE):
                found.add(lang)
        
        return ', '.join(sorted(found)) if found else ''
    
    def extract_technologies(self, text: str) -> str:
        """Extract technologies from text"""
        if not text:
            return ''
        
        text_lower = text.lower()
        found = set()
        
        for tech, pattern in self.technologies.items():
            if re.search(pattern, text_lower, re.IGNORECASE):
                found.add(tech)
        
        return ', '.join(sorted(found)) if found else ''
    
    def extract_specialization(self, text: str) -> str:
        """Extract job specialization"""
        if not text:
            return 'Software Engineer'
        
        text_lower = text.lower()
        
        for key, spec in self.specializations.items():
            if key in text_lower:
                return spec
        
        return 'Software Engineer'
    
    def parse_posted_date(self, card_element) -> str:
        """Parse posted date from card element - FIXED VERSION"""
        today = datetime.now()
        
        try:
            # Find all text in the card
            card_text = card_element.get_text(separator=" ", strip=True)
            
            # Look for "Posted on Nov 28" or similar
            date_pattern = r'Posted on (\w+ \d{1,2})'
            match = re.search(date_pattern, card_text)
            
            if match:
                date_str = match.group(1)
                try:
                    # Parse "Nov 28" format
                    parsed_date = datetime.strptime(date_str, '%b %d')
                    # Use current year
                    result = parsed_date.replace(year=today.year)
                    # If date is in future, use previous year
                    if result > today:
                        result = result.replace(year=today.year - 1)
                    return result.strftime('%Y-%m-%d')
                except:
                    pass
            
            # Look for relative dates: "Posted 2 days ago"
            relative_pattern = r'Posted (\d+)\s+(day|week|month)s?\s+ago'
            match = re.search(relative_pattern, card_text)
            
            if match:
                num = int(match.group(1))
                unit = match.group(2)
                
                if 'day' in unit:
                    return (today - timedelta(days=num)).strftime('%Y-%m-%d')
                elif 'week' in unit:
                    return (today - timedelta(weeks=num)).strftime('%Y-%m-%d')
                elif 'month' in unit:
                    return (today - timedelta(days=num*30)).strftime('%Y-%m-%d')
            
            # Default: use today if cannot parse
            return today.strftime('%Y-%m-%d')
            
        except Exception as e:
            return today.strftime('%Y-%m-%d')
    
    def fetch_job_details(self, job_url: str) -> str:
        """Fetch full job description from detail page"""
        try:
            response = self.session.get(job_url, timeout=15)
            if response.status_code != 200:
                return ''
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find job description
            desc_elem = soup.find('div', class_=lambda x: x and 'description' in str(x).lower())
            if not desc_elem:
                desc_elem = soup.find('section', class_=lambda x: x and 'content' in str(x).lower())
            if not desc_elem:
                desc_elem = soup.find('div', class_=lambda x: x and 'job' in str(x).lower() and 'detail' in str(x).lower())
            if not desc_elem:
                desc_elem = soup.find('main')
            
            if desc_elem:
                return desc_elem.get_text(separator=" ", strip=True)
            return ''
        except Exception:
            return ''
    
    def crawl_category(self, category_id: str, category_name: str, max_pages: int = 100) -> List[Dict]:
        """Crawl one category"""
        jobs = []
        
        print(f"\n{'='*70}")
        print(f"Category: {category_name} (ID: {category_id})")
        print(f"{'='*70}")
        
        for page in range(1, max_pages + 1):
            try:
                # Build URL
                if page == 1:
                    url = f"{self.base_url}/search/category/{category_id}"
                else:
                    url = f"{self.base_url}/search/category/{category_id}?page={page}"
                
                print(f"  Page {page}: Fetching...", end=" ", flush=True)
                
                response = self.session.get(url, timeout=30)
                if response.status_code != 200:
                    print(f"HTTP {response.status_code}")
                    break
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find job cards
                job_cards = soup.find_all(['div', 'article'], class_=lambda x: x and 'job' in str(x).lower())
                
                if not job_cards:
                    job_cards = soup.find_all('a', href=lambda h: h and '/jobs/' in h)
                
                page_count = 0
                for card in job_cards:
                    try:
                        # Job URL
                        link = card if card.name == 'a' else card.find('a', href=lambda h: h and '/jobs/' in h)
                        if not link:
                            continue
                        
                        job_url = link.get('href', '')
                        if not job_url.startswith('http'):
                            job_url = self.base_url + job_url
                        
                        # Job title
                        title_elem = card.find(['h2', 'h3', 'h4'])
                        if not title_elem:
                            title_elem = link
                        job_title = title_elem.get_text(strip=True)
                        
                        if not job_title or len(job_title) < 5:
                            continue
                        
                        # Company
                        company_elem = card.find('a', href=lambda h: h and '/profiles/' in h)
                        if not company_elem:
                            company_elem = card.find(string=lambda s: s and 'At ' in s)
                        company = company_elem.get_text(strip=True).replace('At ', '') if company_elem else 'Unknown'
                        
                        # Parse date from card (FIXED)
                        posted_date = self.parse_posted_date(card)
                        
                        # Extract info from title and card text
                        full_text = job_title + " " + card.get_text(separator=" ", strip=True)
                        
                        # Fetch job details if enabled
                        if self.fetch_details:
                            print(f".", end="", flush=True)
                            job_desc = self.fetch_job_details(job_url)
                            if job_desc:
                                full_text = job_title + " " + job_desc
                            time.sleep(random.uniform(0.5, 1.5))
                        
                        languages = self.extract_languages(full_text)
                        specialization = self.extract_specialization(full_text)
                        technologies = self.extract_technologies(full_text)
                        
                        job = {
                            'job_title': job_title,
                            'languages': languages,
                            'specialization': specialization,
                            'technologies': technologies,
                            'company': company,
                            'posted_date': posted_date,
                            'source': 'TheMuse',
                            'url': job_url
                        }
                        
                        jobs.append(job)
                        page_count += 1
                        
                    except Exception as e:
                        continue
                
                if page_count == 0:
                    print(f"No jobs found, stopping")
                    break
                
                print(f" {page_count} jobs | Total: {len(jobs)}")
                
                # Delay between requests
                time.sleep(random.uniform(2, 4))
                
            except Exception as e:
                print(f"Error: {e}")
                break
        
        return jobs
    
    def run(self, max_pages_per_category: int = 100, target_jobs: int = 10000):
        """Run crawler for all categories"""
        print("="*80)
        print("THE MUSE CRAWLER v2 - WITH FULL JOB DETAILS")
        print(f"Target: {target_jobs} jobs")
        print(f"Fetch details: {'YES (slower but complete data)' if self.fetch_details else 'NO (faster but incomplete)'}")
        print("="*80)
        
        all_jobs = []
        
        for category_id, category_name in self.categories:
            if len(all_jobs) >= target_jobs:
                print(f"   Target reached, stopping")
                break
            
            jobs = self.crawl_category(category_id, category_name, max_pages_per_category)
            all_jobs.extend(jobs)
            print(f"   {category_name}: {len(jobs)} jobs | Total: {len(all_jobs)}")
        
        # Remove duplicates
        print(f"\n{'='*80}")
        print(f"Total jobs collected: {len(all_jobs)}")
        
        # Save to CSV with date suffix
        output_dir = "data/raw"
        os.makedirs(output_dir, exist_ok=True)
        today_str = datetime.now().strftime('%Y-%m-%d')
        output_file = os.path.join(output_dir, f"themuse_raw_{today_str}.csv")
        
        df = pd.DataFrame(all_jobs)
        df = df.drop_duplicates(subset=['job_title', 'company'], keep='first')
        
        df.to_csv(output_file, index=False, encoding='utf-8-sig')
        
        print(f" Saved {len(df)} unique jobs to: {output_file}")
        print(f" Format: JOB | Ngôn ngữ | Chuyên ngành | Công nghệ | Công ty | Ngày tuyển")
        print(f"{'='*80}")
        
        # Show stats
        print(f"\n STATISTICS:")
        print(f"  Jobs with languages: {len(df[df['languages'] != ''])}/{len(df)} ({len(df[df['languages'] != ''])/len(df)*100:.1f}%)")
        print(f"  Jobs with technologies: {len(df[df['technologies'] != ''])}/{len(df)} ({len(df[df['technologies'] != ''])/len(df)*100:.1f}%)")
        
        # Check date distribution
        print(f"\n  Date Distribution (sample):")
        print(df['posted_date'].value_counts().head(10))
        
        print(f"\n  Top 10 Languages:")
        lang_counts = {}
        for langs in df[df['languages'] != '']['languages']:
            for lang in str(langs).split(', '):
                lang_counts[lang] = lang_counts.get(lang, 0) + 1
        for lang, count in sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"    {lang}: {count}")
        
        print(f"\n  Top 10 Specializations:")
        for spec, count in df['specialization'].value_counts().head(10).items():
            print(f"    {spec}: {count}")
        
        return output_file


if __name__ == '__main__':
    crawler = TheMuseCrawler(fetch_details=True)
    crawler.run(max_pages_per_category=200, target_jobs=10000)
