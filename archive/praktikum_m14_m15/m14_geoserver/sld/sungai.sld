<?xml version="1.0" encoding="UTF-8"?>
<StyledLayerDescriptor version="1.0.0"
  xmlns="http://www.opengis.net/sld" xmlns:ogc="http://www.opengis.net/ogc"
  xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.opengis.net/sld http://schemas.opengis.net/sld/1.0.0/StyledLayerDescriptor.xsd">
  <NamedLayer>
    <Name>sungai</Name>
    <UserStyle>
      <Title>Sungai dan irigasi</Title>
      <FeatureTypeStyle>
        <Rule>
          <Name>Sungai</Name><Title>Sungai</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>jenis</ogc:PropertyName><ogc:Literal>Sungai</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          
          <LineSymbolizer><Stroke><CssParameter name="stroke">#2B7BBA</CssParameter><CssParameter name="stroke-width">1.8</CssParameter><CssParameter name="stroke-linecap">round</CssParameter></Stroke></LineSymbolizer>
        </Rule>
        <Rule>
          <Name>Saluran Irigasi</Name><Title>Saluran Irigasi</Title>
          <ogc:Filter><ogc:PropertyIsEqualTo><ogc:PropertyName>jenis</ogc:PropertyName><ogc:Literal>Saluran Irigasi</ogc:Literal></ogc:PropertyIsEqualTo></ogc:Filter>
          
          <LineSymbolizer><Stroke><CssParameter name="stroke">#6BAED6</CssParameter><CssParameter name="stroke-width">1</CssParameter><CssParameter name="stroke-dasharray">4 2</CssParameter><CssParameter name="stroke-linecap">round</CssParameter></Stroke></LineSymbolizer>
        </Rule>
      </FeatureTypeStyle>
    </UserStyle>
  </NamedLayer>
</StyledLayerDescriptor>
