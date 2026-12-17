<?xml version="1.0" encoding="UTF-8"?>
<StyledLayerDescriptor version="1.0.0"
  xmlns="http://www.opengis.net/sld" xmlns:ogc="http://www.opengis.net/ogc"
  xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.opengis.net/sld http://schemas.opengis.net/sld/1.0.0/StyledLayerDescriptor.xsd">
  <NamedLayer>
    <Name>sekolah</Name>
    <UserStyle>
      <Title>Sekolah per jenjang</Title>
      <FeatureTypeStyle>
        <Rule>
          <Name>SD</Name><Title>SD</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>jenjang</ogc:PropertyName><ogc:Literal>SD</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PointSymbolizer><Graphic>
            <Mark><WellKnownName>circle</WellKnownName>
              <Fill><CssParameter name="fill">#6BAED6</CssParameter></Fill>
              <Stroke><CssParameter name="stroke">#FFFFFF</CssParameter><CssParameter name="stroke-width">1</CssParameter></Stroke>
            </Mark><Size>7</Size>
          </Graphic></PointSymbolizer>
        </Rule>
        <Rule>
          <Name>SMP</Name><Title>SMP</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>jenjang</ogc:PropertyName><ogc:Literal>SMP</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PointSymbolizer><Graphic>
            <Mark><WellKnownName>circle</WellKnownName>
              <Fill><CssParameter name="fill">#3182BD</CssParameter></Fill>
              <Stroke><CssParameter name="stroke">#FFFFFF</CssParameter><CssParameter name="stroke-width">1</CssParameter></Stroke>
            </Mark><Size>8</Size>
          </Graphic></PointSymbolizer>
        </Rule>
        <Rule>
          <Name>SMA</Name><Title>SMA</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>jenjang</ogc:PropertyName><ogc:Literal>SMA</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PointSymbolizer><Graphic>
            <Mark><WellKnownName>circle</WellKnownName>
              <Fill><CssParameter name="fill">#08519C</CssParameter></Fill>
              <Stroke><CssParameter name="stroke">#FFFFFF</CssParameter><CssParameter name="stroke-width">1</CssParameter></Stroke>
            </Mark><Size>9</Size>
          </Graphic></PointSymbolizer>
        </Rule>
        <Rule>
          <Name>SMK</Name><Title>SMK</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>jenjang</ogc:PropertyName><ogc:Literal>SMK</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          <PointSymbolizer><Graphic>
            <Mark><WellKnownName>circle</WellKnownName>
              <Fill><CssParameter name="fill">#756BB1</CssParameter></Fill>
              <Stroke><CssParameter name="stroke">#FFFFFF</CssParameter><CssParameter name="stroke-width">1</CssParameter></Stroke>
            </Mark><Size>9</Size>
          </Graphic></PointSymbolizer>
        </Rule>
      </FeatureTypeStyle>
    </UserStyle>
  </NamedLayer>
</StyledLayerDescriptor>
