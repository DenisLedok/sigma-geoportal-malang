<?xml version="1.0" encoding="UTF-8"?>
<StyledLayerDescriptor version="1.0.0"
  xmlns="http://www.opengis.net/sld" xmlns:ogc="http://www.opengis.net/ogc"
  xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.opengis.net/sld http://schemas.opengis.net/sld/1.0.0/StyledLayerDescriptor.xsd">
  <NamedLayer>
    <Name>tutupan_lahan</Name>
    <UserStyle>
      <Title>Tutupan lahan</Title>
      <FeatureTypeStyle>
        <Rule>
          <Name>Hutan</Name><Title>Hutan</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>kelas</ogc:PropertyName><ogc:Literal>Hutan</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PolygonSymbolizer>
            <Fill><CssParameter name="fill">#2D6A2D</CssParameter><CssParameter name="fill-opacity">0.85</CssParameter></Fill>
            <Stroke><CssParameter name="stroke">#2D6A2D</CssParameter><CssParameter name="stroke-width">0.2</CssParameter></Stroke>
          </PolygonSymbolizer>
        </Rule>
        <Rule>
          <Name>Semak/Rumput</Name><Title>Semak/Rumput</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>kelas</ogc:PropertyName><ogc:Literal>Semak/Rumput</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PolygonSymbolizer>
            <Fill><CssParameter name="fill">#B5C97A</CssParameter><CssParameter name="fill-opacity">0.85</CssParameter></Fill>
            <Stroke><CssParameter name="stroke">#B5C97A</CssParameter><CssParameter name="stroke-width">0.2</CssParameter></Stroke>
          </PolygonSymbolizer>
        </Rule>
        <Rule>
          <Name>Sawah</Name><Title>Sawah</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>kelas</ogc:PropertyName><ogc:Literal>Sawah</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PolygonSymbolizer>
            <Fill><CssParameter name="fill">#F2E86D</CssParameter><CssParameter name="fill-opacity">0.85</CssParameter></Fill>
            <Stroke><CssParameter name="stroke">#F2E86D</CssParameter><CssParameter name="stroke-width">0.2</CssParameter></Stroke>
          </PolygonSymbolizer>
        </Rule>
        <Rule>
          <Name>Ladang/Tegalan</Name><Title>Ladang/Tegalan</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>kelas</ogc:PropertyName><ogc:Literal>Ladang/Tegalan</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PolygonSymbolizer>
            <Fill><CssParameter name="fill">#E0B16A</CssParameter><CssParameter name="fill-opacity">0.85</CssParameter></Fill>
            <Stroke><CssParameter name="stroke">#E0B16A</CssParameter><CssParameter name="stroke-width">0.2</CssParameter></Stroke>
          </PolygonSymbolizer>
        </Rule>
        <Rule>
          <Name>Permukiman</Name><Title>Permukiman</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>kelas</ogc:PropertyName><ogc:Literal>Permukiman</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PolygonSymbolizer>
            <Fill><CssParameter name="fill">#D9534F</CssParameter><CssParameter name="fill-opacity">0.85</CssParameter></Fill>
            <Stroke><CssParameter name="stroke">#D9534F</CssParameter><CssParameter name="stroke-width">0.2</CssParameter></Stroke>
          </PolygonSymbolizer>
        </Rule>
        <Rule>
          <Name>Lahan Terbuka/Pantai</Name><Title>Lahan Terbuka/Pantai</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>kelas</ogc:PropertyName><ogc:Literal>Lahan Terbuka/Pantai</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PolygonSymbolizer>
            <Fill><CssParameter name="fill">#EEE3C0</CssParameter><CssParameter name="fill-opacity">0.85</CssParameter></Fill>
            <Stroke><CssParameter name="stroke">#EEE3C0</CssParameter><CssParameter name="stroke-width">0.2</CssParameter></Stroke>
          </PolygonSymbolizer>
        </Rule>
        <Rule>
          <Name>Badan Air</Name><Title>Badan Air</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>kelas</ogc:PropertyName><ogc:Literal>Badan Air</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PolygonSymbolizer>
            <Fill><CssParameter name="fill">#3B7DD8</CssParameter><CssParameter name="fill-opacity">0.85</CssParameter></Fill>
            <Stroke><CssParameter name="stroke">#3B7DD8</CssParameter><CssParameter name="stroke-width">0.2</CssParameter></Stroke>
          </PolygonSymbolizer>
        </Rule>
        <Rule>
          <Name>Mangrove</Name><Title>Mangrove</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>kelas</ogc:PropertyName><ogc:Literal>Mangrove</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PolygonSymbolizer>
            <Fill><CssParameter name="fill">#1F9E89</CssParameter><CssParameter name="fill-opacity">0.85</CssParameter></Fill>
            <Stroke><CssParameter name="stroke">#1F9E89</CssParameter><CssParameter name="stroke-width">0.2</CssParameter></Stroke>
          </PolygonSymbolizer>
        </Rule>
      </FeatureTypeStyle>
    </UserStyle>
  </NamedLayer>
</StyledLayerDescriptor>
