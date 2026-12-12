# 系列封面提示词

代入当前任务的实际值，不把占位符或阿波罗案例当成固定文案。先查看实际输入，按比例选用对应模板；没有车辆图时不虚构“Input image 2”，改写为已确认的车型、颜色和外观描述。

新封面的模板只作风格参照。只有用户要求直接修改现有封面时，才将那张封面标为编辑目标。

```text
Create a new cover in the same Chinese automotive cover series using the
supplied style and vehicle references.

Input image 1: STYLE AND LAYOUT REFERENCE. Follow its dark monumental concrete
garage, warm diagonal sunlight from upper right, reflective dark floor,
realistic materials, framing and typography treatment.
Input image 2: identity reference for the CURRENT CAR. Use this vehicle's exact
model, paint colour, wheels, headlights, any existing wing and body details. Do not copy the
template car's body parts. Preserve realistic full-size proportions and contact
shadows. Default pose: nose facing RIGHT, low front-three-quarter view.

Exact top headline: "{TOP_TITLE}". White, very bold upright Chinese sans serif,
short black dimensional shadow, centered ABOVE the car.
Exact bottom line: "{MODEL_NAME}". Vivid red, very heavy italic lettering,
black extruded shadow, centered BELOW the car.
Render supplied characters, spacing, punctuation and capitalization exactly.
Do not put both text lines at the top. No extra slogans, labels or account marks
unless explicitly specified. Keep shadows inside comfortable outer margins.

The car is the large central hero. Show its complete nose, wheels and any
existing rear wing without edge clipping. Do not add a wing to a car without
one. Keep all text readable and separate from the vehicle.
Use the template's concrete interior and golden light, not the vehicle-reference
background, unless the current user specifically asks for another background.

Output one finished {ASPECT_RATIO} cover. Compose for this ratio, not by stretching
or clipping another layout. Request the highest supported native resolution.
```

4:3 保持中央完整的横向车身，上下标题各有独立空间。3:4 重新安排竖向留白，车依然足够大，不把横版缩成中间一小条。其他比例同样单独构图。

局部返修使用下面的短模板，将所有保留项写成当前图中实际存在的内容。两种比例分别把各自的现有图作为编辑目标，不能重新套回阿波罗示例。

```text
Edit target: the supplied current {ASPECT_RATIO} cover.
Change only: {REQUESTED_CHANGE}.
Preserve: {CURRENT_CAR_AND_COLOUR_EXCEPT_REQUESTED_CHANGE}, both text lines
except the requested text edit, their font treatments and positions, the
concrete garage, warm diagonal light, floor reflections and composition.
Exact top headline: "{TOP_TITLE}".
Exact bottom line: "{MODEL_NAME}".
Keep the current aspect ratio. Return one complete finished cover.
```
