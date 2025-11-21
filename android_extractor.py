import json
import os
from pathlib import Path

class AndroidComponentExtractor:
    def __init__(self):
        self.components = {
            'activities': [],
            'layouts': [],
            'resources': {},
            'permissions': [],
            'features': [],
            'navigation': []
        }
    
    def extract_from_analysis(self, apk_analysis):
        """Extract components from APK analysis"""
        print("Extracting Android components from analysis...")
        
        # Extract activities
        self.extract_activities(apk_analysis)
        
        # Extract UI components
        self.extract_ui_components(apk_analysis)
        
        # Extract resources
        self.extract_all_resources(apk_analysis)
        
        # Extract permissions and features
        self.extract_permissions_and_features(apk_analysis)
        
        # Extract navigation flow
        self.extract_navigation(apk_analysis)
        
        return self.components
    
    def extract_activities(self, apk_analysis):
        """Extract activity information"""
        manifest_activities = apk_analysis.get('manifest', {}).get('activities', [])
        androguard_activities = apk_analysis.get('activities', [])
        
        all_activities = []
        
        # Use manifest activities as primary source
        for activity in manifest_activities:
            activity_info = {
                'name': activity.get('name', ''),
                'label': activity.get('label', ''),
                'theme': activity.get('theme', ''),
                'launcher': activity.get('launcher', False),
                'layout_files': self.find_activity_layouts(activity.get('name', ''), apk_analysis)
            }
            all_activities.append(activity_info)
        
        # Add any activities from androguard not in manifest
        manifest_activity_names = [a.get('name', '') for a in manifest_activities]
        for activity_name in androguard_activities:
            if activity_name not in manifest_activity_names:
                all_activities.append({
                    'name': activity_name,
                    'label': '',
                    'theme': '',
                    'launcher': False,
                    'layout_files': self.find_activity_layouts(activity_name, apk_analysis)
                })
        
        self.components['activities'] = all_activities
    
    def find_activity_layouts(self, activity_name, apk_analysis):
        """Find layout files associated with an activity"""
        layout_files = []
        ui_components = apk_analysis.get('ui_components', {})
        all_layouts = ui_components.get('layouts', [])
        
        # Simple heuristic: look for layout files that might match activity name
        activity_simple_name = activity_name.split('.')[-1].lower()
        
        for layout in all_layouts:
            layout_name = layout.get('file_name', '').replace('.xml', '').lower()
            if activity_simple_name in layout_name or 'activity' in layout_name:
                layout_files.append(layout.get('file_name'))
        
        return layout_files[:5]  # Limit to 5 potential layouts
    
    def extract_ui_components(self, apk_analysis):
        """Extract detailed UI components from layouts"""
        ui_data = apk_analysis.get('ui_components', {})
        layouts = ui_data.get('layouts', [])
        
        all_views = []
        
        for layout in layouts:
            layout_views = self.extract_views_from_layout(layout)
            all_views.extend(layout_views)
        
        self.components['layouts'] = {
            'total_layouts': len(layouts),
            'views': all_views,
            'common_components': self.analyze_common_components(all_views)
        }
    
    def extract_views_from_layout(self, layout_data):
        """Extract views from a layout recursively"""
        views = []
        
        def process_view(view_data, parent=None):
            view_info = {
                'type': view_data.get('type', ''),
                'id': view_data.get('attributes', {}).get('android:id', ''),
                'text': view_data.get('attributes', {}).get('android:text', ''),
                'hint': view_data.get('attributes', {}).get('android:hint', ''),
                'background': view_data.get('attributes', {}).get('android:background', ''),
                'layout_width': view_data.get('attributes', {}).get('android:layout_width', ''),
                'layout_height': view_data.get('attributes', {}).get('android:layout_height', ''),
                'visibility': view_data.get('attributes', {}).get('android:visibility', 'visible'),
                'clickable': view_data.get('attributes', {}).get('android:clickable', ''),
                'children': []
            }
            
            # Clean up ID
            if view_info['id'] and '@+id/' in view_info['id']:
                view_info['id'] = view_info['id'].replace('@+id/', '')
            
            # Process children
            for child in view_data.get('children', []):
                child_view = process_view(child, view_info['type'])
                view_info['children'].append(child_view)
            
            views.append(view_info)
            return view_info
        
        if 'views' in layout_data:
            process_view(layout_data['views'])
        
        return views
    
    def analyze_common_components(self, all_views):
        """Analyze and categorize common UI components"""
        components = {
            'buttons': [],
            'text_views': [],
            'edit_texts': [],
            'image_views': [],
            'lists': [],
            'menus': []
        }
        
        for view in all_views:
            view_type = view.get('type', '').lower()
            
            if 'button' in view_type:
                components['buttons'].append(view)
            elif 'textview' in view_type:
                components['text_views'].append(view)
            elif 'edittext' in view_type:
                components['edit_texts'].append(view)
            elif 'imageview' in view_type:
                components['image_views'].append(view)
            elif 'recyclerview' in view_type or 'listview' in view_type:
                components['lists'].append(view)
            elif 'menu' in view_type:
                components['menus'].append(view)
        
        return components
    
    def extract_all_resources(self, apk_analysis):
        """Extract all resources"""
        ui_components = apk_analysis.get('ui_components', {})
        resources_data = apk_analysis.get('resources', {})
        
        self.components['resources'] = {
            'colors': ui_components.get('colors', []),
            'dimensions': ui_components.get('dimensions', []),
            'strings': ui_components.get('strings', []),
            'drawables': resources_data.get('drawables', []),
            'layouts': resources_data.get('layouts', []),
            'menus': resources_data.get('menus', [])
        }
    
    def extract_permissions_and_features(self, apk_analysis):
        """Extract permissions and identify features"""
        permissions = apk_analysis.get('permissions', {})
        
        # Add permissions
        for category, perms in permissions.items():
            self.components['permissions'].extend(perms)
        
        # Identify features based on permissions and components
        features = []
        
        # Camera feature
        if any('camera' in perm.lower() for perm in self.components['permissions']):
            features.append('camera')
        
        # Location feature
        if any('location' in perm.lower() for perm in self.components['permissions']):
            features.append('location')
        
        # Internet feature
        if any('internet' in perm.lower() for perm in self.components['permissions']):
            features.append('internet')
        
        # Storage feature
        if any('storage' in perm.lower() or 'write_external' in perm.lower() 
               for perm in self.components['permissions']):
            features.append('storage')
        
        # UI features
        if len(self.components['layouts']['common_components']['lists']) > 0:
            features.append('list_display')
        
        if len(self.components['layouts']['common_components']['image_views']) > 0:
            features.append('image_display')
        
        if len(self.components['layouts']['common_components']['edit_texts']) > 0:
            features.append('user_input')
        
        self.components['features'] = features
    
    def extract_navigation(self, apk_analysis):
        """Extract navigation flow between activities"""
        activities = self.components['activities']
        navigation = []
        
        # Find launcher activity
        launcher_activity = None
        for activity in activities:
            if activity.get('launcher'):
                launcher_activity = activity
                break
        
        if launcher_activity:
            navigation.append({
                'type': 'launcher',
                'from': 'APP_ENTRY',
                'to': launcher_activity['name'],
                'description': 'App entry point'
            })
        
        # Simple navigation: assume activities can navigate to each other
        for i, from_activity in enumerate(activities):
            for j, to_activity in enumerate(activities):
                if i != j:
                    navigation.append({
                        'type': 'activity_navigation',
                        'from': from_activity['name'],
                        'to': to_activity['name'],
                        'description': f'Navigate from {from_activity["name"]} to {to_activity["name"]}'
                    })
        
        self.components['navigation'] = navigation

def extract_android_spec(apk_analysis_path):
    """Main function to extract Android spec from analysis"""
    with open(apk_analysis_path, 'r', encoding='utf-8') as f:
        apk_analysis = json.load(f)
    
    extractor = AndroidComponentExtractor()
    android_spec = extractor.extract_from_analysis(apk_analysis)
    
    return android_spec

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Extract Android components from APK analysis")
    parser.add_argument("analysis_file", help="Path to apk_analysis.json")
    parser.add_argument("--out", default="android_spec.json", help="Output file")
    
    args = parser.parse_args()
    
    spec = extract_android_spec(args.analysis_file)
    
    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(spec, f, indent=2)
    
    print(f"Android spec written to {args.out}")