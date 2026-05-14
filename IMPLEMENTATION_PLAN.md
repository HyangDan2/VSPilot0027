# DWG Square Automation Plan

## Goal

Build a Python program that:

1. converts a `DWG` file into a format Python can control
2. detects the main object in the drawing
3. draws square shapes into that main object
4. converts the modified file back to `DWG`

## Step 1: Convert `DWG` Into A Python-Friendly Format

Python does not reliably edit native `DWG` files directly, so the first step is to convert the file into a format Python can handle well.

### Recommended format

Convert:

- `DWG` -> `DXF`

### Why

`DXF` is much easier to read and modify in Python using libraries such as `ezdxf`.

### Mode

This project will use **automatic conversion mode**.

That means the Python program itself should run the conversion step automatically, without requiring the user to manually prepare a `DXF` first.

### Recommended tool

Use an external converter that the Python code can call, such as:

- `ODA File Converter`

The program should:

- accept a source `DWG`
- call the converter automatically
- generate a `DXF`
- continue to Step 2 without manual intervention

### Expected implementation

- prepare one sample `DWG`
- convert it to `DXF` automatically from Python
- confirm the converted file opens correctly
- confirm Python can load the converted file

### Result of Step 1

A drawing file in `DXF` format that Python can inspect and modify.

## Step 2: Detect The Main Object

After conversion, the program needs to identify the main object in the drawing.

### Possible meaning of "main object"

This may mean:

- the largest closed geometry
- the main part outline
- the object on a specific layer
- the object nearest the center of the drawing
- a specific block or grouped entity

### First implementation approach

Start with a simple rule for detecting the main object, for example:

- choose the largest closed polyline

or

- choose geometry from a target layer

### Expected implementation

- read all major entities from the `DXF`
- filter candidate objects
- choose one object as the main object
- record its position and boundary information
- render a graphical preview that highlights the detected object

### Result of Step 2

The program can identify one target object where squares should be added.

It should also show the detection result graphically so the user can verify it quickly.

## Step 3: Draw Squares Into The Main Object

Once the target object is detected, the program adds square shapes to it.

### First implementation approach

Start simple:

- draw one or more fixed-size squares
- place them at predefined positions relative to the main object

Examples:

- center of the main object
- corners of the bounding box
- repeated positions along one edge

### Expected implementation

- calculate placement points from the detected object
- create square geometry in Python
- add the squares to the drawing
- save the modified output file

### Result of Step 3

A new output drawing with square shapes added into the detected main object.

## Step 4: Convert The Modified File Back To `DWG`

After Python finishes editing the `DXF`, the final step is to convert the modified file back into `DWG`.

### Important note

This step is usually not done by pure Python alone.

In most workflows, Python creates the modified `DXF`, and then an external CAD tool or converter changes it back to `DWG`.

### Practical options

- AutoCAD save/export workflow
- ODA File Converter
- another CAD tool that supports `DXF` to `DWG`

### Expected implementation

- save the modified `DXF`
- send that file to a conversion tool
- generate the final `DWG`
- confirm the output opens correctly

### Result of Step 4

A final `DWG` file containing the automatically added squares.

## MVP Output

The first working version should do only this:

1. take one sample `DWG`
2. convert it to `DXF` automatically
3. detect one main object using a simple rule
4. show the detected result graphically
5. draw one or more squares on that object
6. save the modified `DXF`
7. convert the modified file back to `DWG`

## Next Implementation Task

After this plan is approved, the first code task should be:

**Create a small Python project that automatically converts a `DWG` to `DXF`, loads the `DXF`, detects the main candidate object, and renders the detection result graphically.**
