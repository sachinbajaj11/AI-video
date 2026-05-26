import json
import sys
from typing import Dict, List, Tuple

def load_json(filepath: str) -> dict:
    """Load JSON file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error loading {filepath}: {e}")
        sys.exit(1)

def validate_edit_plan(edit_plan: List[Dict]) -> Tuple[List[str], List[str], List[str]]:
    """
    Validate the edit plan and return warnings, errors, and stats.
    
    Returns:
        (errors, warnings, stats)
    """
    errors = []
    warnings = []
    stats = []
    
    total_items = len(edit_plan)
    motion_count = 0
    image_count = 0
    both_count = 0
    timing_issues = 0
    size_issues = 0
    
    for idx, item in enumerate(edit_plan):
        item_id = item.get('sentence_id', idx + 1)
        text = item.get('text', '')[:50]
        
        # Check basic structure
        if 'start' not in item or 'end' not in item:
            errors.append(f"Item {item_id}: Missing start or end time")
        
        sentence_start = item.get('start', 0)
        sentence_end = item.get('end', 0)
        
        if sentence_end <= sentence_start:
            errors.append(f"Item {item_id}: Invalid timing (end <= start)")
        
        # Check motion/image mutual exclusivity
        has_motion = item.get('motion') is not None
        has_image = item.get('image') is not None
        
        if has_motion and has_image:
            errors.append(f"Item {item_id}: Has BOTH motion and image (forbidden)")
            both_count += 1
        
        if has_motion:
            motion_count += 1
            motion = item['motion']
            
            # Check required fields
            if 'type' not in motion:
                errors.append(f"Item {item_id}: Motion missing 'type'")
            if 'prompt' not in motion:
                errors.append(f"Item {item_id}: Motion missing 'prompt'")
            if 'position' not in motion:
                errors.append(f"Item {item_id}: Motion missing 'position'")
            if 'cover' not in motion:
                errors.append(f"Item {item_id}: Motion missing 'cover'")
            
            motion_type = motion.get('type', '')
            position = motion.get('position', '')
            cover = motion.get('cover', {})
            height = cover.get('height', 0)
            width = cover.get('width', 0)
            
            # Check sizing rules
            if motion_type == 'highlight':
                if position != 'background':
                    errors.append(f"Item {item_id}: Type 'highlight' MUST have position 'background' (has '{position}')")
                    size_issues += 1
                if height != 1920:
                    errors.append(f"Item {item_id}: Type 'highlight' MUST have height 1920 (has {height})")
                    size_issues += 1
            
            if width != 1080:
                warnings.append(f"Item {item_id}: Width should be 1080 (has {width})")
            
            if position == 'background' and height != 1920:
                warnings.append(f"Item {item_id}: Position 'background' should have height 1920 (has {height})")
            elif position in ['top', 'bottom'] and height != 960:
                warnings.append(f"Item {item_id}: Position '{position}' should have height 960 (has {height})")
            
            # Check motion timing
            start_motion = motion.get('start_motion')
            end_motion = motion.get('end_motion')
            
            if start_motion is None or end_motion is None:
                warnings.append(f"Item {item_id}: Motion missing start_motion or end_motion")
                timing_issues += 1
            else:
                # Validate motion timing within sentence bounds
                if start_motion < sentence_start:
                    errors.append(f"Item {item_id}: Motion starts before sentence ({start_motion} < {sentence_start})")
                    timing_issues += 1
                if end_motion > sentence_end:
                    errors.append(f"Item {item_id}: Motion ends after sentence ({end_motion} > {sentence_end})")
                    timing_issues += 1
                if end_motion <= start_motion:
                    errors.append(f"Item {item_id}: Invalid motion timing (end <= start)")
                    timing_issues += 1
                
                # Check duration
                duration = end_motion - start_motion
                if duration < 0.3:
                    warnings.append(f"Item {item_id}: Very short motion duration ({duration:.2f}s)")
                elif duration > 15.0:
                    warnings.append(f"Item {item_id}: Very long motion duration ({duration:.2f}s)")
            
            # Check motion_target_text
            motion_target = motion.get('motion_target_text')
            if motion_target:
                # Check if target text is in sentence
                if motion_target.lower() not in text.lower():
                    warnings.append(f"Item {item_id}: motion_target_text not found in sentence")
        
        if has_image:
            image_count += 1
            image = item['image']
            
            # Check required fields
            if 'prompt' not in image:
                errors.append(f"Item {item_id}: Image missing 'prompt'")
            if 'position' not in image:
                errors.append(f"Item {item_id}: Image missing 'position'")
            
            # Check image timing
            start_image = image.get('start_image')
            end_image = image.get('end_image')
            
            if start_image is None or end_image is None:
                warnings.append(f"Item {item_id}: Image missing start_image or end_image")
            else:
                # Validate image timing within sentence bounds
                if start_image < sentence_start:
                    errors.append(f"Item {item_id}: Image starts before sentence")
                if end_image > sentence_end:
                    errors.append(f"Item {item_id}: Image ends after sentence")
                if end_image <= start_image:
                    errors.append(f"Item {item_id}: Invalid image timing (end <= start)")
    
    # Generate stats
    stats.append(f"Total items: {total_items}")
    stats.append(f"Items with motion: {motion_count}")
    stats.append(f"Items with images: {image_count}")
    stats.append(f"Items with BOTH (error): {both_count}")
    stats.append(f"Timing issues: {timing_issues}")
    stats.append(f"Size issues: {size_issues}")
    
    return errors, warnings, stats

def main():
    print("═" * 80)
    print("🔍 MOTION PROMPT VALIDATION")
    print("═" * 80)
    
    # Load edit plan
    filepath = "./output/edit_plan.json"
    print(f"\n📂 Loading {filepath}...")
    
    try:
        edit_plan = load_json(filepath)
    except:
        return
    
    print(f"  ✓ Loaded {len(edit_plan)} items")
    
    # Validate
    print("\n🔍 Validating...")
    errors, warnings, stats = validate_edit_plan(edit_plan)
    
    # Display results
    print("\n" + "═" * 80)
    print("📊 VALIDATION RESULTS")
    print("═" * 80)
    
    # Stats
    print("\n📈 Statistics:")
    for stat in stats:
        print(f"   • {stat}")
    
    # Errors
    if errors:
        print(f"\n❌ ERRORS ({len(errors)}):")
        for error in errors:
            print(f"   • {error}")
    else:
        print("\n✅ No errors found")
    
    # Warnings
    if warnings:
        print(f"\n⚠️  WARNINGS ({len(warnings)}):")
        for warning in warnings[:20]:  # Limit to first 20
            print(f"   • {warning}")
        if len(warnings) > 20:
            print(f"   ... and {len(warnings) - 20} more warnings")
    else:
        print("\n✅ No warnings")
    
    # Summary
    print("\n" + "═" * 80)
    if not errors:
        if not warnings:
            print("🎉 PERFECT! No errors or warnings.")
        else:
            print("✅ GOOD! No errors, but some warnings to review.")
    else:
        print("❌ ISSUES FOUND! Please review and fix errors.")
    print("═" * 80)

if __name__ == "__main__":
    main()