"""
HubSpot CRM Integration Module
Real API integration for production use
"""

import requests
import json
from datetime import datetime
from typing import Dict, List, Optional

class HubSpotClient:
    """Production-ready HubSpot CRM client"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.hubapi.com"
        self.headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
    
    def create_contact(self, lead: Dict) -> Dict:
        """Create contact in HubSpot"""
        url = f"{self.base_url}/crm/v3/objects/contacts"
        
        properties = {
            'email': lead.get('email'),
            'firstname': lead.get('first_name'),
            'lastname': lead.get('last_name'),
            'company': lead.get('company'),
            'jobtitle': lead.get('title'),
            'phone': lead.get('phone'),
            'website': lead.get('linkedin_url'),
            'hs_lead_status': 'NEW',
            'lead_score': str(lead.get('lead_score', 0)),
            'lead_source': 'AI Lead Generation Pipeline',
            'notes_last_updated': datetime.now().isoformat()
        }
        
        # Remove None values
        properties = {k: v for k, v in properties.items() if v}
        
        response = requests.post(url, json={'properties': properties}, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def update_contact(self, contact_id: str, properties: Dict) -> Dict:
        """Update existing contact"""
        url = f"{self.base_url}/crm/v3/objects/contacts/{contact_id}"
        response = requests.patch(url, json={'properties': properties}, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def search_contacts(self, email: str) -> List[Dict]:
        """Search for contact by email"""
        url = f"{self.base_url}/crm/v3/objects/contacts/search"
        
        payload = {
            'filterGroups': [{
                'filters': [{
                    'propertyName': 'email',
                    'operator': 'EQ',
                    'value': email
                }]
            }]
        }
        
        response = requests.post(url, json=payload, headers=self.headers)
        response.raise_for_status()
        return response.json().get('results', [])
    
    def create_deal(self, contact_id: str, lead_score: int) -> Dict:
        """Create deal from qualified lead"""
        url = f"{self.base_url}/crm/v3/objects/deals"
        
        properties = {
            'dealname': f"AI Lead - {datetime.now().strftime('%Y-%m-%d')}",
            'dealstage': 'appointmentscheduled',
            'pipeline': 'default',
            'amount': str(lead_score * 100),
            'closedate': datetime.now().replace(year=datetime.now().year + 1).isoformat(),
            'deal_lead_score': str(lead_score)
        }
        
        response = requests.post(url, json={'properties': properties}, headers=self.headers)
        response.raise_for_status()
        deal = response.json()
        
        # Associate deal with contact
        self.associate_deal_with_contact(deal['id'], contact_id)
        
        return deal
    
    def associate_deal_with_contact(self, deal_id: str, contact_id: str) -> Dict:
        """Create association between deal and contact"""
        url = f"{self.base_url}/crm/v4/objects/deals/{deal_id}/associations/contacts/{contact_id}"
        
        payload = {
            'associationTypes': [{
                'associationCategory': 'HUBSPOT_DEFINED',
                'associationTypeId': 3  # Deal to Contact primary association
            }]
        }
        
        response = requests.put(url, json=payload, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def add_note(self, contact_id: str, note: str) -> Dict:
        """Add note to contact"""
        url = f"{self.base_url}/crm/v3/objects/notes"
        
        properties = {
            'hs_timestamp': datetime.now().isoformat(),
            'hs_note_body': note,
            'hs_attachment_ids': ''
        }
        
        response = requests.post(url, json={'properties': properties}, headers=self.headers)
        response.raise_for_status()
        note_obj = response.json()
        
        # Associate note with contact
        assoc_url = f"{self.base_url}/crm/v4/objects/notes/{note_obj['id']}/associations/contacts/{contact_id}"
        requests.put(assoc_url, json={
            'associationTypes': [{
                'associationCategory': 'HUBSPOT_DEFINED',
                'associationTypeId': 202  # Note to Contact
            }]
        }, headers=self.headers)
        
        return note_obj