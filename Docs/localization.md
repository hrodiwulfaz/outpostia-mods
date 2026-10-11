# Texts and translations

Every text the game shows comes from a CSV file. A mod brings its own CSV files for its title, its description
and the names of the things it adds.

## Where the files go

```
MyMod/
  mod.json
  Localizations/
    en/
      mod.csv
    de/
      mod.csv
```

One folder per language under `Localizations`, named by the language code. English is `en`. The game reads every
`.csv` file below the language folder of an enabled mod, so you may split your texts over several files.

## The format

One text per line: the key, a comma, the text.

```csv
Mod_YourName_Cotton,"Cotton harvest"
ModDescription_YourName_Cotton,"Cotton plants drop cotton, and cotton can be made into cloth."
Entity_Item_Resource_Crop_Technical_Cotton,"Cotton"
```

- Put the text in double quotes. Write a double quote inside the text as two: `"She said ""hello"""`.
- Write a line break as `\n`.
- Keys are case-sensitive.

## Title and description

The mod list shows a title and a description for your mod:

- The key of the title is the `name` from your `mod.json`.
- The key of the description is the `description` from your `mod.json`.

Put both into a file called exactly `Localizations/en/mod.csv`, in lower case. For a mod that is installed but
not enabled, this is the only file the game reads, and it reads only these two keys from it. With any other file
name the list shows the raw name until the mod is enabled.

Publishing takes the title and the description from the English file, so every mod needs `Localizations/en/mod.csv`.

## Texts for your own content

A definition is shown under its `name`: the name is the key of its text. So for a new item with
`"name": "Entity_Item_Resource_Crop_Technical_Cotton"` add a line with that key. Fields like `description` hold a
key as well; add a line for each key you use.

To see how the game does it, open `Data/Localizations/en/Dictionaries` in the game folder and search for the name
of a definition that is close to yours.

## Translating your mod

Add a folder for the language next to `en` with the same keys and translated texts. A key that is missing in a
language falls back to English.

## Adding a language to the game

A mod can add a whole language:

1. Create `Localizations/<code>/` in your mod, for example `de`.
2. Add `locale.json` there with the language's own name: `{"translatedLocaleNameNative": "Deutsch"}`.
3. Add a `Dictionaries` folder with CSV files that hold the game's keys and your translations. The English files
   in `Data/Localizations/en/Dictionaries` of the game folder are the list of keys.

Once the mod is enabled, the language can be picked in the game's settings. Keys you have not translated show in
English.

## Values inside a text

Some of the game's texts have places for values, written in double braces:

```csv
UI_Common_ItemCount,"You have {{ _0 }} items"
UI_Common_ItemsFound,"Found {{ _0 }} {{ if _0 == 1 }}item{{ else }}items{{ end }}"
```

Keep them when you translate: `{{ _0 }}` is the first value, `{{ name }}` is a named one. What goes between the
braces is the Scriban template language; conditions like the plural above work in every text.

`Data/Localizations/README.md` in the game folder is the full reference.
