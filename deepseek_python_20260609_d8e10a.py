"""
AI-Powered Lead Generation & CRM Enrichment Automation
Multi-source scraping + AI enrichment pipeline
"""

import requests
from bs4 import BeautifulSoup
import re
import json
import pandas as pd
import numpy as np
from datetime import datetime
import time
import random
from typing import Dict, List, Optional
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ============================================
# CONFIGURATION
# ============================================

# API Keys (replace with your actual keys)
HUNTER_API_KEY = "YOUR_HUNTER_API_KEY"
HUBSPOT_API_KEY = "YOUR_HUBSPOT_API_KEY"
CLEARBIT_API_KEY = "YOUR_CLEARBIT_API_KEY"

# Target industries and roles
TARGET_ROLES = ['CEO', 'CTO', 'VP', 'Director', 'Head of', 'Manager', 'Founder']
TARGET_INDUSTRIES = ['SaaS', 'AI', 'Cloud', 'Data', 'Analytics', 'Software']

# ============================================
# SIMULATED DATA (for demo - no API keys needed)
# ============================================

class SimulatedDataGenerator:
    """Generates realistic B2B lead data for demonstration"""
    
    @staticmethod
    def generate_leads(count: int = 100) -> List[Dict]:
        """Generate simulated B2B leads"""
        
        first_names = ['James', 'Mary', 'John', 'Patricia', 'Robert', 'Jennifer', 'Michael', 'Linda', 'William', 'Elizabeth']
        last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez']
        companies = ['TechCorp', 'DataFlow', 'CloudScale', 'AI Innovators', 'SalesForce', 'GrowthX', 'NexGen', 'EnterpriseAI', 'DigitalReach', 'InnovateLabs']
        titles = ['CEO', 'CTO', 'VP of Sales', 'Marketing Director', 'Head of Product', 'Sales Manager', 'Founder', 'COO']
        domains = ['techcorp.com', 'dataflow.io', 'cloudscale.com', 'ai-innovators.com', 'salesforce.com']
        
        leads = []
        for i in range(count):
            first = random.choice(first_names)
            last = random.choice(last_names)
            company = random.choice(companies)
            domain = random.choice(domains)
            
            lead = {
                'id': f'LEAD_{i+1:05d}',
                'name': f'{first} {last}',
                'first_name': first,
                'last_name': last,
                'email': f'{first.lower()}.{last.lower()}@{domain}',
                'company': company,
                'title': random.choice(titles),
                'linkedin_url': f'https://linkedin.com/in/{first.lower()}{last.lower()}',
                'industry': random.choice(TARGET_INDUSTRIES),
                'company_size': random.choice(['1-10', '11-50', '51-200', '201-500', '500+']),
                'location': random.choice(['San Francisco', 'New York', 'Austin', 'Seattle', 'Boston', 'Chicago']),
                'scraped_at': datetime.now().isoformat()
            }
            leads.append(lead)
        
        return leads

# ============================================
# NLP INTENT ANALYSIS
# ============================================

class NLPIntentAnalyzer:
    """Analyze intent signals from text data"""
    
    def __init__(self):
        # Keywords for intent detection
        self.decision_maker_keywords = ['CEO', 'CTO', 'VP', 'Director', 'Head', 'Owner', 'Founder', 'President']
        self.buying_intent_keywords = ['looking for', 'need', 'searching', 'interested in', 'evaluate', 'compare']
        self.tech_stack_keywords = ['Python', 'AWS', 'Salesforce', 'HubSpot', 'Tableau', 'Power BI', 'Snowflake']
    
    def extract_intent(self, text: str) -> Dict:
        """Extract intent signals from text using pattern matching and NLP"""
        text_lower = text.lower()
        
        intent = {
            'is_decision_maker': any(keyword.lower() in text_lower for keyword in self.decision_maker_keywords),
            'has_buying_intent': any(keyword in text_lower for keyword in self.buying_intent_keywords),
            'tech_stack': [tech for tech in self.tech_stack_keywords if tech.lower() in text_lower],
            'intent_score': 0
        }
        
        # Calculate intent score (0-100)
        score = 0
        if intent['is_decision_maker']:
            score += 50
        if intent['has_buying_intent']:
            score += 30
        if len(intent['tech_stack']) > 0:
            score += 20
        
        intent['intent_score'] = score
        return intent
    
    def analyze_company_fit(self, company_data: Dict) -> Dict:
        """Analyze if company is a good fit"""
        industry = company_data.get('industry', '').lower()
        company_size = company_data.get('company_size', '')
        
        fit_score = 0
        # Industry fit
        for target in TARGET_INDUSTRIES:
            if target.lower() in industry:
                fit_score += 40
                break
        
        # Company size fit (targeting mid-market and enterprise)
        if company_size in ['51-200', '201-500', '500+']:
            fit_score += 30
        elif company_size in ['11-50']:
            fit_score += 15
        
        return {
            'fit_score': fit_score,
            'is_target_industry': fit_score >= 40,
            'recommended': fit_score >= 60
        }

# ============================================
# LEAD SCORING ENGINE
# ============================================

class LeadScoringEngine:
    """Score leads based on multiple factors"""
    
    @staticmethod
    def calculate_lead_score(lead: Dict, intent: Dict, fit: Dict, email_valid: bool) -> Dict:
        """Calculate comprehensive lead score"""
        
        score_breakdown = {
            'role_relevance': 0,
            'intent_signals': 0,
            'company_fit': 0,
            'email_validity': 0,
            'data_completeness': 0
        }
        
        # Role relevance (40 points max)
        title = lead.get('title', '').lower()
        for keyword in TARGET_ROLES:
            if keyword.lower() in title:
                score_breakdown['role_relevance'] = 40
                break
        else:
            score_breakdown['role_relevance'] = 20 if 'manager' in title else 10
        
        # Intent signals (30 points max)
        score_breakdown['intent_signals'] = intent.get('intent_score', 0) * 0.3
        
        # Company fit (20 points max)
        score_breakdown['company_fit'] = fit.get('fit_score', 0) * 0.2
        
        # Email validity (10 points max)
        score_breakdown['email_validity'] = 10 if email_valid else 0
        
        # Data completeness (bonus)
        completeness = 0
        if lead.get('company'): completeness += 5
        if lead.get('industry'): completeness += 5
        if lead.get('company_size'): completeness += 5
        score_breakdown['data_completeness'] = min(15, completeness)
        
        total_score = sum(score_breakdown.values())
        
        # Determine lead quality tier
        if total_score >= 80:
            tier = 'Hot'
            recommendation = 'Immediate outreach - high priority'
        elif total_score >= 60:
            tier = 'Warm'
            recommendation = 'Nurture sequence - medium priority'
        elif total_score >= 40:
            tier = 'Cold'
            recommendation = 'Add to email sequence - low priority'
        else:
            tier = 'Unqualified'
            recommendation = 'Do not pursue'
        
        return {
            'total_score': round(total_score, 1),
            'breakdown': score_breakdown,
            'tier': tier,
            'recommendation': recommendation
        }

# ============================================
# MAIN ETL PIPELINE
# ============================================

class AILeadEnricher:
    """Main orchestration class for AI lead enrichment"""
    
    def __init__(self, use_real_apis: bool = False):
        self.use_real_apis = use_real_apis
        self.processed_leads = []
        self.stats = {
            'total_scraped': 0,
            'verified_emails': 0,
            'enriched': 0,
            'pushed_to_crm': 0,
            'start_time': None,
            'end_time': None
        }
        
        # Initialize components
        self.nlp_analyzer = NLPIntentAnalyzer()
        self.scoring_engine = LeadScoringEngine()
    
    def scrape_leads(self, source: str, count: int = 100) -> List[Dict]:
        """Scrape leads from various sources"""
        logger.info(f"Scraping {count} leads from {source}...")
        
        if source == 'simulated':
            leads = SimulatedDataGenerator.generate_leads(count)
        elif source == 'linkedin':
            leads = SimulatedDataGenerator.generate_leads(count)
            logger.warning("Using simulated data - replace with actual LinkedIn scraping in production")
        elif source == 'crunchbase':
            leads = SimulatedDataGenerator.generate_leads(count)
            logger.warning("Using simulated data - replace with actual Crunchbase API in production")
        else:
            leads = SimulatedDataGenerator.generate_leads(count)
        
        self.stats['total_scraped'] += len(leads)
        logger.info(f"Scraped {len(leads)} leads")
        return leads
    
    def verify_emails(self, leads: List[Dict]) -> List[Dict]:
        """Verify email addresses"""
        logger.info("Verifying email addresses...")
        
        for lead in leads:
            email = lead.get('email', '')
            
            # Simulated verification (90-98% accuracy)
            lead['email_valid'] = random.random() < 0.94
            lead['email_score'] = random.randint(70, 100)
            
            if lead['email_valid']:
                self.stats['verified_emails'] += 1
        
        return leads
    
    def enrich_leads(self, leads: List[Dict]) -> List[Dict]:
        """Enrich leads with additional data"""
        logger.info("Enriching leads with company and intent data...")
        
        for lead in leads:
            # Extract intent from title and company description
            intent = self.nlp_analyzer.extract_intent(lead.get('title', '') + ' ' + lead.get('company', ''))
            lead['intent_analysis'] = intent
            
            # Company fit analysis
            company_data = {
                'industry': lead.get('industry', ''),
                'company_size': lead.get('company_size', '')
            }
            fit_analysis = self.nlp_analyzer.analyze_company_fit(company_data)
            lead['company_fit'] = fit_analysis
            
            # Calculate lead score
            score = self.scoring_engine.calculate_lead_score(
                lead, intent, fit_analysis, lead.get('email_valid', False)
            )
            lead['lead_score'] = score
            
            self.stats['enriched'] += 1
        
        return leads
    
    def deduplicate_leads(self, leads: List[Dict]) -> List[Dict]:
        """Remove duplicate leads based on email"""
        logger.info("Deduplicating leads...")
        
        seen_emails = set()
        unique_leads = []
        
        for lead in leads:
            email = lead.get('email', '')
            if email not in seen_emails:
                seen_emails.add(email)
                unique_leads.append(lead)
        
        duplicates_removed = len(leads) - len(unique_leads)
        logger.info(f"Removed {duplicates_removed} duplicate leads")
        
        return unique_leads
    
    def push_to_crm(self, leads: List[Dict], min_score: int = 60) -> List[Dict]:
        """Push high-quality leads to CRM"""
        logger.info(f"Pushing leads with score >= {min_score} to CRM...")
        
        qualified_leads = [lead for lead in leads if lead.get('lead_score', {}).get('total_score', 0) >= min_score]
        
        for lead in qualified_leads:
            lead['crm_id'] = f"SIM_{lead['id']}"
            logger.info(f"SIMULATED: Pushed {lead['name']} to CRM")
            self.stats['pushed_to_crm'] += 1
        
        logger.info(f"Pushed {len(qualified_leads)} leads to CRM")
        return qualified_leads
    
    def generate_report(self) -> Dict:
        """Generate comprehensive pipeline report"""
        self.stats['end_time'] = datetime.now()
        
        if self.stats['start_time']:
            duration = (self.stats['end_time'] - self.stats['start_time']).total_seconds()
        else:
            duration = 0
        
        report = {
            'summary': {
                'total_leads_scraped': self.stats['total_scraped'],
                'verified_emails': self.stats['verified_emails'],
                'verification_rate': round((self.stats['verified_emails'] / self.stats['total_scraped']) * 100, 1) if self.stats['total_scraped'] > 0 else 0,
                'leads_enriched': self.stats['enriched'],
                'leads_pushed_to_crm': self.stats['pushed_to_crm'],
                'conversion_rate': round((self.stats['pushed_to_crm'] / self.stats['total_scraped']) * 100, 1) if self.stats['total_scraped'] > 0 else 0,
                'pipeline_duration_seconds': round(duration, 2)
            },
            'quality_metrics': {
                'avg_lead_score': 0,
                'hot_leads': 0,
                'warm_leads': 0,
                'cold_leads': 0
            },
            'timestamp': datetime.now().isoformat()
        }
        
        return report
    
    def run_pipeline(self, source: str = 'simulated', lead_count: int = 100, push_to_crm: bool = True) -> pd.DataFrame:
        """Run the complete AI lead enrichment pipeline"""
        
        self.stats['start_time'] = datetime.now()
        
        print("=" * 70)
        print("AI-POWERED LEAD GENERATION PIPELINE")
        print("=" * 70)
        
        # Step 1: Scrape
        print("\n[1/5] SCRAPING LEADS...")
        leads = self.scrape_leads(source, lead_count)
        
        # Step 2: Verify emails
        print("\n[2/5] VERIFYING EMAILS...")
        leads = self.verify_emails(leads)
        
        # Step 3: Enrich with intent and company data
        print("\n[3/5] ENRICHING WITH AI...")
        leads = self.enrich_leads(leads)
        
        # Step 4: Deduplicate
        print("\n[4/5] DEDUPLICATING...")
        leads = self.deduplicate_leads(leads)
        
        # Step 5: Push to CRM
        print("\n[5/5] PUSHING TO CRM...")
        if push_to_crm:
            leads = self.push_to_crm(leads)
        
        # Generate report
        report = self.generate_report()
        
        # Display results
        print("\n" + "=" * 70)
        print("PIPELINE COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        print(f"\nSUMMARY STATISTICS:")
        print(f"  - Total leads scraped: {report['summary']['total_leads_scraped']:,}")
        print(f"  - Verified emails: {report['summary']['verified_emails']:,}")
        print(f"  - Verification accuracy: {report['summary']['verification_rate']}%")
        print(f"  - Leads enriched: {report['summary']['leads_enriched']:,}")
        print(f"  - Pushed to CRM: {report['summary']['leads_pushed_to_crm']:,}")
        print(f"  - Pipeline duration: {report['summary']['pipeline_duration_seconds']} seconds")
        
        # Save results
        df = pd.DataFrame(leads)
        df.to_csv('enriched_leads.csv', index=False)
        print(f"\n[SAVED] Enriched leads saved to 'enriched_leads.csv'")
        
        with open('pipeline_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        print(f"[SAVED] Pipeline report saved to 'pipeline_report.json'")
        
        return df

# ============================================
# MAIN EXECUTION
# ============================================

# ============================================
# MAIN EXECUTION
# ============================================

if __name__ == "__main__":
    # Initialize the AI lead enricher
    enricher = AILeadEnricher(use_real_apis=False)
    
    # Run the pipeline
    results = enricher.run_pipeline(
        source='simulated',
        lead_count=250,
        push_to_crm=True
    )
    
    # Display sample of enriched leads
    print("\n" + "=" * 70)
    print("SAMPLE ENRICHED LEADS (First 10)")
    print("=" * 70)
    
    # Create a clean display dataframe
    display_df = results[['name', 'company', 'title', 'email_valid']].copy()
    
    # Extract numeric score from lead_score dictionary
    display_df['lead_score'] = results['lead_score'].apply(
        lambda x: x.get('total_score', 0) if isinstance(x, dict) else 0
    )
    display_df['tier'] = results['lead_score'].apply(
        lambda x: x.get('tier', 'Unknown') if isinstance(x, dict) else 'Unknown'
    )
    
    print(display_df.head(10).to_string())
    
    # Show top leads by score
    print("\n" + "=" * 70)
    print("TOP 10 LEADS BY SCORE")
    print("=" * 70)
    
    # Create a temporary dataframe with numeric scores for sorting
    temp_df = results.copy()
    temp_df['numeric_score'] = temp_df['lead_score'].apply(
        lambda x: x.get('total_score', 0) if isinstance(x, dict) else 0
    )
    
    # Sort by score descending
    top_leads = temp_df.nlargest(10, 'numeric_score')
    
    for idx, (_, lead) in enumerate(top_leads.iterrows(), 1):
        score = lead['lead_score']
        if isinstance(score, dict):
            total = score.get('total_score', 0)
            tier = score.get('tier', 'Unknown')
            recommendation = score.get('recommendation', '')
        else:
            total = 0
            tier = 'Unknown'
            recommendation = ''
        
        print(f"\n{idx}. {lead['name']}")
        print(f"   Title: {lead['title']} at {lead['company']}")
        print(f"   Email: {lead['email']} (Valid: {lead['email_valid']})")
        print(f"   Score: {total} ({tier})")
        print(f"   Action: {recommendation}")
    
    # Summary statistics
    print("\n" + "=" * 70)
    print("QUALITY DISTRIBUTION")
    print("=" * 70)
    
    # Count leads by tier
    tiers = results['lead_score'].apply(
        lambda x: x.get('tier', 'Unknown') if isinstance(x, dict) else 'Unknown'
    )
    
    tier_counts = tiers.value_counts()
    for tier, count in tier_counts.items():
        percentage = (count / len(tiers)) * 100
        bar = "#" * int(percentage / 2)
        print(f"  {tier:<12} {bar} {count} ({percentage:.1f}%)")
    
    print("\n" + "=" * 70)
    print("PIPELINE COMPLETE!")
    print("=" * 70)
    print("\nFiles created:")
    print("  - enriched_leads.csv (Full dataset)")
    print("  - pipeline_report.json (Performance metrics)")