# 系列封面提示词

代入当前任务的实际值，不把占位符或阿波罗案例当成固定文案。先查看两张输入图，按比例选用对应模板。

```text
Edit the attached cover template to make another cover in exactly the same
Chinese automotive cover series.

Input image 1: style/layout edit target. Preserve its dark monumental concrete
garage, warm diagonal sunlight from upper right, reflective dark floor,
realistic materials, framing and typography treatment.
Input image 2: identity reference for the CURRENT CAR. Use this vehicle's exact
model, paint colour, wheels, headlights, wing and body details. Do not copy the
template car's body parts. Preserve realistic full-size proportions and contact
shadows. Default pose: nose facing RIGHT, low front-three-quarter view.

Exact top headline: "{TOP_TITLE}". White, very bold upright Chinese sans serif,
short black dimensional shadow, centered ABOVE the car.
Exact bottom line: "{MODEL_NAME}". Vivid red, very heavy italic lettering,
black extruded shadow, centered BELOW the car.
Render supplied characters, spacing, punctuation and capitalization exactly.
Do not put both text lines at the top. No extra slogans, labels or account marks
unless explicitly specified. Keep shadows inside comfortable outer margins.

The car is the large central hero. Show its complete nose, wheels and rear wing
without edge clipping. Keep all text readable and separate from the vehicle.
Use the template's concrete interior and golden light, not the vehicle-reference
background, unless the current user specifically asks for another background.

Output one finished {ASPECT_RATIO} cover. Compose for this ratio, not by stretching
or clipping another layout. Request the highest supported native resolution.
```

4:3 保持中央完整的横向车身，上下标题各有独立空间。3:4 重新安排竖向留白，车依然足够大，不把横版缩成中间一小条。其他比例同样单独构图。

用户只要求改字时，保持已认可车辆、色彩、背景与构图，仅修正目标文字；要求换车时，保留系列字体和布景，重新核对车辆身份。
